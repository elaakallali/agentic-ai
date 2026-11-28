// Field names intentionally match contracts/openapi.yaml.
export type LanguageCode =
  | "fr"
  | "ar"
  | "tn-ar"
  | "tn-latn"
  | "en"
  | "dz"
  | "ly"
  | "de"
  | "tr";

export type Intent =
  | "search_lots"
  | "compare_zones"
  | "get_procedure"
  | "get_afi_service"
  | "qualify_project"
  | "general_afi_question"
  | "out_of_scope";

export interface SourceReference {
  title: string;
  reference: string;
  url?: string | null;
}
export interface LotResult {
  id: number; zone_id: string; zone_name: string; lot_number?: string | null;
  surface_m2: number; price_per_m2?: number | null; status: string;
  latitude?: number | null; longitude?: number | null; reasons: string[];
}
export interface ChatRequest {
  message: string; language?: LanguageCode | null;
  history: Array<{ role: 'user' | 'assistant'; content: string }>;
  context?: { zone_id?: string | null; lot_id?: number | null } | null;
}
export interface ChatResponse {
  message: string; language: LanguageCode; intent: Intent;
  results: LotResult[]; sources: SourceReference[]; degraded_mode: boolean;
}
export interface SearchCriteria { region: string; min_surface: number | null; max_price: number | null; }
