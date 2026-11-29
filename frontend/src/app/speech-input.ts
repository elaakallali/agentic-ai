/** Browser adapter. Produces editable text only; it never sends a chat message. */
export type VoiceIssue = 'unsupported' | 'permission' | 'no-speech' | 'network' | 'audio' | 'language' | 'failed' | 'limit' | 'busy' | 'configuration' | 'connection' | null;
export interface VoiceState { active: boolean; stopping: boolean; review: boolean; issue: VoiceIssue; }
export interface RecognitionResults {
  length: number;
  [index: number]: { isFinal: boolean; length: number; [index: number]: { transcript: string } };
}
export interface RecognitionEngine {
  lang: string; continuous: boolean; interimResults: boolean; maxAlternatives: number;
  onstart: (() => void) | null;
  onresult: ((event: { results: RecognitionResults }) => void) | null;
  onerror: ((event: { error: string }) => void) | null;
  onend: (() => void) | null;
  start(): void; stop(): void; abort(): void;
}
export type RecognitionConstructor = new () => RecognitionEngine;
export function browserRecognition(): RecognitionConstructor | undefined {
  if (typeof window === 'undefined') return undefined;
  const browser = window as unknown as { SpeechRecognition?: RecognitionConstructor; webkitSpeechRecognition?: RecognitionConstructor };
  return browser.SpeechRecognition ?? browser.webkitSpeechRecognition;
}
export function speechLocale(language: string): string {
  return ({fr:'fr-FR',en:'en-US',ar:'ar-SA','tn-ar':'ar-TN','tn-latn':'ar-TN'} as Record<string,string>)[language] ?? 'fr-FR';
}
export class SpeechInput {
  state: VoiceState = { active:false, stopping:false, review:false, issue:null };
  private engine: RecognitionEngine | null = null;
  private timer: ReturnType<typeof setTimeout> | null = null;
  private base = '';
  private finalText = '';
  private latestText = '';
  constructor(private readonly ctor: RecognitionConstructor | undefined,
    private readonly update: (state: VoiceState, text?: string) => void) {}
  get supported() { return !!this.ctor; }
  start(draft: string, locale: string) {
    if (this.state.active) return;
    if (!this.ctor) { this.publish({issue:'unsupported'}); return; }
    if (draft.length >= 500) { this.publish({issue:'limit'}); return; }
    this.base = draft.trimEnd(); this.finalText = ''; this.latestText = '';
    this.publish({active:true,stopping:false,review:false,issue:null});
    try {
      const engine = new this.ctor(); this.engine = engine;
      engine.lang = locale; engine.continuous = true; engine.interimResults = true; engine.maxAlternatives = 1;
      engine.onstart = () => { if(this.engine === engine) this.publish({active:true}); };
      engine.onresult = event => {
        if (this.engine !== engine) return;
        const finals: string[] = [], interim: string[] = [];
        // The result list is a snapshot. Rebuild rather than append repeated interim words.
        for(let i=0;i<event.results.length;i++) {
          const result = event.results[i];
          if(result.length) (result.isFinal ? finals : interim).push(result[0].transcript.trim());
        }
        this.finalText = finals.join(' ');
        const recognized = [...finals,...interim].filter(Boolean).join(' ');
        // Some engines end/error before issuing a final result. Keep what the user saw.
        if(recognized) this.latestText = recognized;
        const combined = this.compose(this.latestText);
        this.publish({issue:combined.length>500?'limit':null},combined.slice(0,500));
        if(combined.length>=500) this.stop();
      };
      engine.onerror = event => {
        if(this.engine !== engine) return;
        const issue: VoiceIssue = event.error === 'not-allowed' || event.error === 'service-not-allowed' ? 'permission'
          : event.error === 'no-speech' ? 'no-speech' : event.error === 'network' ? 'network'
          : event.error === 'audio-capture' ? 'audio' : event.error === 'language-not-supported' ? 'language' : 'failed';
        this.finish(issue);
      };
      engine.onend = () => { if(this.engine === engine) this.finish(this.state.issue ?? (this.latestText ? null : 'no-speech')); };
      this.timer = setTimeout(() => { if(this.engine === engine) this.finish('failed'); },60000);
      engine.start();
    } catch { this.finish('failed'); }
  }
  stop() {
    if (!this.engine || this.state.stopping) return;
    this.publish({stopping:true});
    if(this.timer) clearTimeout(this.timer);
    const engine = this.engine;
    this.timer = setTimeout(() => { if(this.engine === engine) this.finish(this.state.issue); },2500);
    try { engine.stop(); } catch { this.finish('failed'); }
  }
  cancel() {
    this.detach();
    this.publish({active:false,stopping:false,review:false,issue:null});
  }
  private finish(issue: VoiceIssue) {
    const text=this.compose(this.latestText).slice(0,500);
    const review=!!this.latestText;
    this.detach();
    this.publish({active:false,stopping:false,review,issue},text);
  }
  private compose(text: string) { return this.base + (this.base && text ? ' ' : '') + text; }
  private detach() {
    if(this.timer) clearTimeout(this.timer); this.timer=null;
    const engine=this.engine; this.engine=null;
    if(engine) { engine.onstart=null; engine.onresult=null; engine.onerror=null; engine.onend=null; try{engine.abort();}catch{} }
  }
  private publish(patch: Partial<VoiceState>, text?: string) {
    this.state={...this.state,...patch}; this.update(this.state,text);
  }
}
