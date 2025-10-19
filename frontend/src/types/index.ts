export interface AddressComponents {
  postal_code?: string;
  prefecture?: string;
  city?: string;
  town_area?: string;
  building_number?: string;
  full_text: string;
}

export interface AddressMatches {
  postal_code?: string;
  prefecture?: string;
  city?: string;
}

export interface AddressSuggestion {
  type: 'postal_code' | 'prefecture' | 'city' | 'city_suggestion' | 'postal_code_suggestion';
  text: string;
  postal_code?: string;
  confidence: number;
}

export interface AddressNormalizationResult {
  original_address: string;
  normalized_address: string;
  confidence_score: number;
  components: AddressComponents;
  matches: AddressMatches;
  suggestions: AddressSuggestion[];
  applied_rules: string[];
}

export interface Prefecture {
  id: number;
  code: string;
  name_kanji: string;
  name_hiragana: string;
  name_katakana: string;
  name_romaji: string;
}

export interface City {
  id: number;
  name_kanji: string;
  name_hiragana: string;
  name_katakana: string;
  name_romaji: string;
  prefecture_id: number;
}

export interface PostalCode {
  id: number;
  code: string;
  prefecture_name: string;
  city_name?: string;
  town_area_kanji?: string;
  town_area_hiragana?: string;
}
