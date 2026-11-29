import {ChangeDetectorRef, Component, OnInit, AfterViewChecked, inject} from '@angular/core';
import {CommonModule, DOCUMENT} from '@angular/common';
import {FormsModule} from '@angular/forms';

class ApiError extends Error {constructor(readonly status:number){super("request_failed");}}
interface Unit {location:string;text:string;}
interface SourceDocument {id:string;filename:string;extension:string;size:number;source_url:string|null;status:string;unit_count:number;warnings:string[];units?:Unit[];}
interface Hit extends Unit {document_id:string;filename:string;unit_index:number;}
const FR={title:'Touhemi · Marchés publics',workspace:'Espace AFI',library:'Référentiel documentaire',intro:'Importez vos documents et vérifiez les informations à la source.',documents:'Documents',upload:'Importer un document',formats:'PDF, Word (.docx), Excel (.xlsx) · 20 Mo maximum',loading:'Chargement…',uploading:'Importation en cours…',empty:'Aucun document importé.',source:'Source',status:'État',passages:'passages',preview:'Contenu extrait',select:'Sélectionnez un document pour consulter son contenu.',original:'Télécharger l’original',drive:'Consulter la source',search:'Rechercher',placeholder:'Un mot-clé, une référence…',keyword:'Recherche par mots-clés',keywordNote:'La recherche s’effectue dans le texte importé. Les réponses de l’assistant seront ajoutées après la vérification des sources.',noResults:'Aucun passage correspondant.',results:'Résultats',clear:'Fermer les résultats',refresh:'Actualiser',models:'Modèles locaux',installed:'Installé',pending:'En attente',offline:'Ollama indisponible',busy:'Traitement…',ready:'Texte extrait',partial:'À compléter',needs_ocr:'OCR nécessaire',emptyStatus:'Sans texte',error:'Impossible de terminer cette opération. Vérifiez que le backend fonctionne.',invalid:'Fichier non pris en charge ou illisible. Utilisez un PDF, DOCX ou XLSX de 20 Mo maximum.',imported:'Document importé.',duplicate:'Ce document est déjà présent.',warnings:'Points à vérifier',language:'Langue de l’interface',raw:'Les valeurs et références sont conservées pour vérification. Aucun montant ou délai n’est interprété automatiquement.',back:'Retour aux documents'};
const AR:typeof FR={title:'Touhemi · الصفقات العمومية',workspace:'فضاء AFI',library:'المرجع الوثائقي',intro:'استورد الوثائق وتحقق من المعلومات بالرجوع إلى مصادرها.',documents:'الوثائق',upload:'استيراد وثيقة',formats:'PDF وWord (.docx) وExcel (.xlsx) · حتى 20 ميغابايت',loading:'جارٍ التحميل…',uploading:'جارٍ الاستيراد…',empty:'لا توجد وثائق مستوردة.',source:'المصدر',status:'الحالة',passages:'مقاطع',preview:'النص المستخرج',select:'اختر وثيقة للاطلاع على محتواها.',original:'تنزيل الملف الأصلي',drive:'عرض المصدر',search:'بحث',placeholder:'كلمة أو مرجع…',keyword:'البحث بالكلمات',keywordNote:'يتم البحث في النص المستورد. ستُضاف إجابات المساعد بعد التحقق من المصادر.',noResults:'لا توجد مقاطع مطابقة.',results:'النتائج',clear:'إغلاق النتائج',refresh:'تحديث',models:'النماذج المحلية',installed:'مثبّت',pending:'قيد الانتظار',offline:'Ollama غير متاح',busy:'جارٍ المعالجة…',ready:'تم استخراج النص',partial:'غير مكتمل',needs_ocr:'يلزم التعرف الضوئي',emptyStatus:'دون نص',error:'تعذر إتمام العملية. تحقق من تشغيل الخادم.',invalid:'ملف غير مدعوم أو غير قابل للقراءة. استخدم PDF أو DOCX أو XLSX لا يتجاوز 20 ميغابايت.',imported:'تم استيراد الوثيقة.',duplicate:'الوثيقة موجودة مسبقًا.',warnings:'نقاط للمراجعة',language:'لغة الواجهة',raw:'تُحفظ القيم والمراجع للتحقق منها. لا يتم تفسير المبالغ أو الآجال تلقائيًا.',back:'العودة إلى الوثائق'};

@Component({selector:'app-touhemi',standalone:true,imports:[CommonModule,FormsModule],templateUrl:'./touhemi.component.html',styleUrl:'./touhemi.component.css'})
export class TouhemiComponent implements OnInit, AfterViewChecked {
  private cdr=inject(ChangeDetectorRef);
  private dom=inject(DOCUMENT);
  focusedUnit:number|null=null;
  private pendingUnit:number|null=null;
  ngAfterViewChecked(){
    if(this.pendingUnit===null||this.opening)return;
    const target=this.dom.getElementById("unit-"+this.pendingUnit);
    if(target){target.scrollIntoView({block:"nearest"});this.pendingUnit=null;}
  }
  language:'fr'|'ar'='fr'; get t(){return this.language==='ar'?AR:FR;}
  documents:SourceDocument[]=[]; selected:SourceDocument|null=null;
  selectedId=''; private selectionVersion=0;
  loading=true;uploading=false;opening=false;searching=false;
  message='';error=false;query='';hits:Hit[]|null=null;
  modelState:{ollama:boolean;installed:string[]}|null=null;
  ngOnInit(){void this.initialize();}
  async initialize(){await Promise.all([this.reloadDocuments(),this.reloadModels()]);}
  private async request<T>(url:string,options?:RequestInit):Promise<T>{
    const response=await fetch(url,options);if(!response.ok)throw new ApiError(response.status);return response.json();
  }
  async reloadDocuments(){
    this.loading=true;
    try{this.documents=await this.request<SourceDocument[]>('/api/v1/touhemi/documents');if(!this.selectedId&&this.documents.length)await this.open(this.documents[0].id);}
    catch{this.message=this.t.error;this.error=true;}
    finally{this.loading=false;this.cdr.markForCheck();}
  }
  async reloadModels(){
    try{this.modelState=await this.request('/api/v1/touhemi/models');}catch{this.modelState={ollama:false,installed:[]};}
    finally{this.cdr.markForCheck();}
  }
  installed(name:string){return this.modelState?.installed.some(value=>value===name||value===name+':latest')??false;}
  async open(id:string,unitIndex:number|null=null){
    this.focusedUnit=unitIndex;this.pendingUnit=unitIndex;
    const version=++this.selectionVersion;this.selectedId=id;this.opening=true;
    try{const document=await this.request<SourceDocument>('/api/v1/touhemi/documents/'+id);if(version===this.selectionVersion)this.selected=document;}
    catch{if(version===this.selectionVersion){this.message=this.t.error;this.error=true;}}
    finally{if(version===this.selectionVersion)this.opening=false;this.cdr.markForCheck();}
  }
  async pick(event:Event){
    const input=event.target as HTMLInputElement,file=input.files?.[0];if(!file)return;
    if(!/\.(pdf|docx|xlsx)$/i.test(file.name)||file.size>20*1024*1024){this.message=this.t.invalid;this.error=true;input.value='';return;}
    this.uploading=true;this.message='';this.hits=null;
    try{
      const form=new FormData();form.append('file',file);
      const result=await this.request<{document:SourceDocument;duplicate:boolean}>('/api/v1/touhemi/documents',{method:'POST',body:form});
      this.selectionVersion++;this.selected=result.document;this.selectedId=result.document.id;this.opening=false;
      await this.reloadDocuments();this.message=result.duplicate?this.t.duplicate:this.t.imported;this.error=false;
    }catch(error){this.message=error instanceof ApiError&&error.status<500?this.t.invalid:this.t.error;this.error=true;}
    finally{this.uploading=false;input.value='';this.cdr.markForCheck();}
  }
  async search(){
    if(this.query.trim().length<2||this.searching)return;
    this.searching=true;
    try{this.hits=(await this.request<{results:Hit[]}>('/api/v1/touhemi/search?q='+encodeURIComponent(this.query.trim()))).results;}
    catch{this.message=this.t.error;this.error=true;}
    finally{this.searching=false;this.cdr.markForCheck();}
  }
  status(value:string){return value==='ready'?this.t.ready:value==='partial'?this.t.partial:value==='needs_ocr'?this.t.needs_ocr:this.t.emptyStatus;}
  size(bytes:number){return bytes<1024*1024?Math.ceil(bytes/1024)+' KB':(bytes/1024/1024).toFixed(1)+' MB';}
}
