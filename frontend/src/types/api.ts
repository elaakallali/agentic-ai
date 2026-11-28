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
  url?: string;
}

export interface LotResult {
  id: number;
  zoneId: string;
  zoneName: string;
  lotNumber?: string;
  surfaceM2: number;
  pricePerM2?: number;
  status: string;
  latitude?: number;
  longitude?: number;
  reasons: string[];
}

export interface ChatRequest {
  message: string;
  language?: LanguageCode;
  history: Array<{ role: "user" | "assistant"; content: string }>;
  context?: {
    zoneId?: string;
    lotId?: number;
  };
}

export interface ChatResponse {
  message: string;
  language: LanguageCode;
  intent: Intent;
  results: LotResult[];
  sources: SourceReference[];
  degradedMode: boolean;
}

