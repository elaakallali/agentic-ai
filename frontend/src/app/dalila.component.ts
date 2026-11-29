import { ChangeDetectorRef, Component, ElementRef, HostListener, OnDestroy, ViewChild, inject } from '@angular/core';
import { CommonModule, DOCUMENT } from '@angular/common';
import { FormsModule } from '@angular/forms';
import type { LanguageCode, LotResult, SourceReference, SearchCriteria } from '../types/api';
import { DalilaService } from './services/dalila.service';
import { copyFor } from './ui-copy';
import { IconComponent } from './icon.component';
import { LocalSpeechInput } from './local-speech-input';
import { VoiceService } from './services/voice.service';
import { voiceCopyFor } from './voice-copy';

interface Message { id: number; role: 'user' | 'assistant'; content: string; sources?: SourceReference[]; }
@Component({ selector: 'app-dalila', standalone: true, imports: [CommonModule, FormsModule, IconComponent], templateUrl: './dalila.component.html', styleUrl: './dalila.component.css' })
export class DalilaComponent implements OnDestroy {
  readonly api = inject(DalilaService);
  private readonly document = inject(DOCUMENT);
  private readonly cdr = inject(ChangeDetectorRef);
  private readonly voiceApi = inject(VoiceService);
  readonly speech = new LocalSpeechInput((audio,filename,language,signal)=>this.voiceApi.transcribe(audio,filename,language,signal), (_state, text) => {
    if (text !== undefined) { this.draft = text; this.saveDraft(); }
    this.cdr.markForCheck();
  });
  @ViewChild('conversation') conversation?: ElementRef<HTMLElement>;
  @ViewChild('messageInput') messageInput?: ElementRef<HTMLTextAreaElement>;
  language: LanguageCode = 'fr';
  speechLanguage = 'auto';
  view: 'explore' | 'services' = 'explore';
  mobileTab: 'chat' | 'results' = 'chat';
  draft = this.restoreDraft(); messages: Message[] = []; lots = this.api.examples();
  criteria: SearchCriteria = { region: '', min_surface: null, max_price: null };
  selectedLot: LotResult | null = null;
  busy = false; searching = false; error = ''; searchError = '';
  private sequence = 0; private revision = 0;
  private detailTrigger: HTMLElement | null = null;
  get t() { return copyFor(this.language); }
  get v() { return voiceCopyFor(this.language); }
  get voiceIssue() {
    const issue=this.speech.state.issue;
    return issue ? ({unsupported:this.v.unsupported,permission:this.v.permission,'no-speech':this.v.noSpeech,
      network:this.v.network,audio:this.v.audio,language:this.v.language,failed:this.v.failed,limit:this.v.limit,busy:this.v.busy,configuration:this.v.configuration,
      connection:this.rtl?'هذه الصفحة غير متصلة بالخادم. افتح http://127.0.0.1:5173':this.language==='en'?'This page is not connected to the backend. Open http://127.0.0.1:5173.':'Cette page n’est pas reliée au backend. Ouvrez http://127.0.0.1:5173.'})[issue] : '';
  }
  @HostListener('document:visibilitychange') onVisibilityChange() {
    // Stop capture when leaving the page, but do not throw away an in-flight transcript.
    if(this.document.hidden && this.speech.state.active && !this.speech.state.stopping) this.speech.stop();
  }
  saveDraft() {
    try { const storage=this.document.defaultView?.sessionStorage; if(this.draft)storage?.setItem('dalila-message-draft',this.draft);else storage?.removeItem('dalila-message-draft'); } catch {}
  }
  private restoreDraft():string {
    try{return this.document.defaultView?.sessionStorage.getItem('dalila-message-draft')??'';}catch{return '';}
  }
  get rtl() { return this.language === 'ar' || this.language === 'tn-ar'; }
  ngOnDestroy() { this.speech.cancel(); }
  toggleMicrophone() {
    if(this.speech.state.active) this.speech.stop();
    else if(!this.busy) this.speech.start(this.draft,this.speechLanguage);
  }
  navigate(view: 'explore' | 'services') { this.speech.cancel(); this.view=view; }
  setMobileTab(tab: 'chat' | 'results') { if(tab !== 'chat') this.speech.cancel(); this.mobileTab=tab; }
  changeLanguage() {
    this.speech.cancel();
    this.document.documentElement.lang = this.language === 'tn-ar' ? 'ar-TN' : this.language === 'tn-latn' ? 'fr-TN' : this.language;
    this.document.documentElement.dir = this.rtl ? 'rtl' : 'ltr';
  }
  reset() {
    this.speech.cancel();
    this.revision++; this.messages = []; this.draft = ''; this.error = ''; this.searchError = '';
    this.saveDraft();
    this.criteria = { region: '', min_surface: null, max_price: null };
    this.lots = this.api.examples(); this.busy = false; this.searching = false;
    this.view = 'explore'; this.mobileTab = 'chat';
  }
  async search() {
    if (this.searching) return;
    this.speech.cancel();
    this.searchError = ''; this.searching = true;
    const revision = this.revision;
    try {
      const results = await this.api.search({ ...this.criteria });
      if (revision !== this.revision) return;
      this.lots = results; this.mobileTab = 'results';
    } catch { if (revision === this.revision) this.searchError = this.t.error; }
    finally { if (revision === this.revision) { this.searching = false; this.cdr.markForCheck(); } }
  }
  clearFilters() { this.criteria = { region: '', min_surface: null, max_price: null }; void this.search(); }
  async send(text = this.draft) {
    text = text.trim();
    if (!text || text.length > 500 || this.busy || this.speech.state.active) return;
    this.speech.cancel();
    const history = this.messages.slice(-20).map(({role,content}) => ({role,content}));
    this.messages.push({ id: ++this.sequence, role: 'user', content: text });
    this.draft = ''; this.error = ''; this.busy = true;
    this.saveDraft();
    const revision = this.revision;
    this.scrollToLatest();
    try {
      const response = await this.api.chat({ message: text, language: this.language, history,
        context: this.selectedLot ? { zone_id: this.selectedLot.zone_id, lot_id: this.selectedLot.id } : null });
      if (revision !== this.revision) return;
      this.messages.push({id: ++this.sequence, role: 'assistant', content: response.message, sources: response.sources});
      if (response.intent === 'search_lots') this.lots = response.results;
      this.scrollToLatest();
    } catch { if (revision === this.revision) this.error = this.t.error; }
    finally { if (revision === this.revision) { this.busy = false; this.cdr.markForCheck(); } }
  }
  retry() {
    const last = this.messages.at(-1);
    if (last?.role === 'user') { this.messages.pop(); void this.send(last.content); }
  }
  keydown(event: KeyboardEvent) {
    if (event.key === 'Enter' && !event.shiftKey && !event.isComposing) { event.preventDefault(); void this.send(); }
  }
  start(text: string) { this.view = 'explore'; this.mobileTab = 'chat'; void this.send(text); }
  openLot(lot: LotResult, event: Event) {
    this.speech.cancel();
    this.detailTrigger = event.currentTarget as HTMLElement; this.selectedLot = lot;
    setTimeout(() => this.document.querySelector<HTMLButtonElement>('.dialog-close')?.focus());
  }
  closeLot() { this.selectedLot = null; this.detailTrigger?.focus(); }
  askAboutLot() {
    const lot = this.selectedLot; if (!lot) return;
    this.draft = `${this.t.lot} ${lot.lot_number} · ${lot.zone_name} · ${lot.surface_m2} m²`;
    this.saveDraft();
    this.closeLot(); this.view = 'explore'; this.mobileTab = 'chat';
    setTimeout(() => this.messageInput?.nativeElement.focus());
  }
  dialogKey(event: KeyboardEvent) {
    if (event.key === 'Escape') { this.closeLot(); return; }
    if (event.key !== 'Tab') return;
    const elements = this.document.querySelectorAll<HTMLElement>('.detail-dialog button, .detail-dialog a');
    const first = elements[0], last = elements[elements.length - 1];
    if (event.shiftKey && this.document.activeElement === first) { event.preventDefault(); last.focus(); }
    else if (!event.shiftKey && this.document.activeElement === last) { event.preventDefault(); first.focus(); }
  }
  formatArea(area: number) { return new Intl.NumberFormat(this.rtl ? 'ar-TN' : this.language === 'en' ? 'en-GB' : 'fr-FR').format(area); }
  safeUrl(url?: string | null): string | null { return url && /^https?:\/\//i.test(url) ? url : null; }
  private scrollToLatest() { setTimeout(() => { const el = this.conversation?.nativeElement; if (el) el.scrollTop = el.scrollHeight; }); }
}
