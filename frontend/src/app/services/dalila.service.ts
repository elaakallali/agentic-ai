import { Injectable, inject } from '@angular/core';
import { HttpClient, HttpParams } from '@angular/common/http';
import { firstValueFrom } from 'rxjs';
import type { ChatRequest, ChatResponse, LotResult, SearchCriteria } from '../../types/api';

// Switch only after the team validates the data layer. Never store model keys here.
export const API_CONFIG = { useMock: true, baseUrl: 'http://localhost:8000/api/v1' };
const EXAMPLES: LotResult[] = [
  { id: 900001, zone_id: 'demo-sousse', zone_name: 'Sousse · Zone exemple A', lot_number: 'D-01', surface_m2: 3200, price_per_m2: null, status: 'unverified', reasons: [] },
  { id: 900002, zone_id: 'demo-sfax', zone_name: 'Sfax · Zone exemple B', lot_number: 'D-02', surface_m2: 5000, price_per_m2: null, status: 'unverified', reasons: [] },
  { id: 900003, zone_id: 'demo-bizerte', zone_name: 'Bizerte · Zone exemple C', lot_number: 'D-03', surface_m2: 2400, price_per_m2: null, status: 'unverified', reasons: [] },
];
@Injectable({ providedIn: 'root' })
export class DalilaService {
  private readonly http = inject(HttpClient);
  readonly isDemo = API_CONFIG.useMock;
  examples(): LotResult[] { return EXAMPLES.map(lot => ({ ...lot, reasons: [...lot.reasons] })); }
  async search(criteria: SearchCriteria): Promise<LotResult[]> {
    if (!API_CONFIG.useMock) {
      let params = new HttpParams();
      if (criteria.region) params = params.set('region', criteria.region);
      if (criteria.min_surface !== null) params = params.set('min_surface', criteria.min_surface);
      if (criteria.max_price !== null) params = params.set('max_price', criteria.max_price);
      return firstValueFrom(this.http.get<LotResult[]>(`${API_CONFIG.baseUrl}/lots`, { params }));
    }
    await new Promise(resolve => setTimeout(resolve, 400));
    return this.examples().filter(lot => (!criteria.region || lot.zone_name.startsWith(criteria.region)) &&
      (criteria.min_surface === null || lot.surface_m2 >= criteria.min_surface));
  }
  async chat(request: ChatRequest): Promise<ChatResponse> {
    if (!API_CONFIG.useMock) return firstValueFrom(this.http.post<ChatResponse>(`${API_CONFIG.baseUrl}/chat`, request));
    await new Promise(resolve => setTimeout(resolve, 600));
    const language = request.language ?? 'fr';
    const text = request.message.toLowerCase();
    const region = ['Sousse', 'Sfax', 'Bizerte'].find(r => text.includes(r.toLowerCase())) ??
      (text.includes('سوسة') ? 'Sousse' : text.includes('صفاقس') ? 'Sfax' : text.includes('بنزرت') ? 'Bizerte' : '');
    const surface = text.match(/(\d[\d\s\u202f]*)\s*(?:m²|m2|متر|م²)/);
    const minimum = surface ? Number(surface[1].replace(/\s/g,'')) : null;
    const procedure = /démarche|procédure|service|dossier|attestation|acquérir|steps|certificate|application|إجراءات|خدمات|ملف|شهادة/.test(text);
    const rtl = language === 'ar' || language === 'tn-ar';
    const results = procedure ? [] : this.examples().filter(lot => (!region || lot.zone_name.startsWith(region)) && (minimum === null || lot.surface_m2 >= minimum));
    const message = procedure
      ? language === 'en' ? 'Let’s clarify your request. Are you acquiring land, requesting a certificate, or preparing an application? This demo does not provide an official document checklist.'
        : rtl ? 'لنوضّح حاجتك: هل تريد اقتناء أرض أم طلب شهادة أم تحضير ملف؟ هذا العرض لا يقدم قائمة وثائق رسمية.'
        : language === 'tn-latn' ? 'Chnowa test7a9: terrain, attestation walla t7adhir dossier? Hédhi démo, el procédures يلزم تتأكد mel AFI.'
        : 'Précisons votre besoin : acquisition d’un terrain, attestation ou préparation d’un dossier ? Ce scénario ne fournit pas encore de liste officielle de pièces.'
      : language === 'en' ? `${results.length ? 'Here are matching fictional land examples.' : 'No fictional examples match your request.'} What is your activity and preferred region? Availability and prices must be confirmed with AFI.`
        : rtl ? `${results.length ? 'إليك أمثلة خيالية مطابقة لطلبك.' : 'لا توجد أمثلة خيالية مطابقة لطلبك.'} ما هو نشاطك والجهة المفضلة؟ يجب تأكيد التوفر والأسعار لدى الوكالة.`
        : language === 'tn-latn' ? 'Haw amthla fictifs bech tjarrab. Chnowa el activité mte3ek w win t7eb? El soum w disponibilité يلزم يتأكدوا mel AFI.'
        : `${results.length ? 'Voici des exemples fictifs correspondant à votre demande.' : 'Aucun exemple fictif ne correspond à votre demande.'} Quelle est votre activité et votre région préférée ? Les prix et disponibilités restent à confirmer auprès de l’AFI.`;
    return { message, language, intent: procedure ? 'get_procedure' : 'search_lots', results,
      sources: [{ title: 'Scénario de démonstration local', reference: 'demo:local' }], degraded_mode: true };
  }
}
