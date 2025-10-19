import re
import jaconv
from sqlalchemy.orm import Session
from models import Prefecture, City, PostalCode, NormalizationRule, AddressNormalizationLog
from typing import List, Dict, Optional, Tuple
import json

class EnhancedJapaneseAddressNormalizer:
    """
    Enhanced Japanese address normalization engine following professional standards
    Based on comprehensive normalization rules for Japanese addresses
    """
    
    def __init__(self, db: Session):
        self.db = db
        self.normalization_rules = self._load_normalization_rules()
        
        # Character width normalization mappings
        self.fullwidth_to_halfwidth = {
            # Numbers (priority: high)
            '０': '0', '１': '1', '２': '2', '３': '3', '４': '4', 
            '５': '5', '６': '6', '７': '7', '８': '8', '９': '9',
            
            # English letters
            'Ａ': 'A', 'Ｂ': 'B', 'Ｃ': 'C', 'Ｄ': 'D', 'Ｅ': 'E', 'Ｆ': 'F', 'Ｇ': 'G',
            'Ｈ': 'H', 'Ｉ': 'I', 'Ｊ': 'J', 'Ｋ': 'K', 'Ｌ': 'L', 'Ｍ': 'M', 'Ｎ': 'N',
            'Ｏ': 'O', 'Ｐ': 'P', 'Ｑ': 'Q', 'Ｒ': 'R', 'Ｓ': 'S', 'Ｔ': 'T', 'Ｕ': 'U',
            'Ｖ': 'V', 'Ｗ': 'W', 'Ｘ': 'X', 'Ｙ': 'Y', 'Ｚ': 'Z',
            'ａ': 'a', 'ｂ': 'b', 'ｃ': 'c', 'ｄ': 'd', 'ｅ': 'e', 'ｆ': 'f', 'ｇ': 'g',
            'ｈ': 'h', 'ｉ': 'i', 'ｊ': 'j', 'ｋ': 'k', 'ｌ': 'l', 'ｍ': 'm', 'ｎ': 'n',
            'ｏ': 'o', 'ｐ': 'p', 'ｑ': 'q', 'ｒ': 'r', 'ｓ': 's', 'ｔ': 't', 'ｕ': 'u',
            'ｖ': 'v', 'ｗ': 'w', 'ｘ': 'x', 'ｙ': 'y', 'ｚ': 'z',
            
            # Symbols
            '（': '(', '）': ')', '－': '-', '・': '·', '　': ' ',
            '～': '~', '〜': '-', 'ー': '-', '―': '-', '－': '-',
        }
        
        # Kanji number conversion (for address numbers only)
        self.kanji_to_number = {
            '一': '1', '二': '2', '三': '3', '四': '4', '五': '5',
            '六': '6', '七': '7', '八': '8', '九': '9', '十': '10',
            '十一': '11', '十二': '12', '十三': '13', '十四': '14', '十五': '15',
            '十六': '16', '十七': '17', '十八': '18', '十九': '19', '二十': '20',
            '二十一': '21', '二十二': '22', '二十三': '23', '二十四': '24', '二十五': '25',
            '二十六': '26', '二十七': '27', '二十八': '28', '二十九': '29', '三十': '30',
        }
        
        # Old/variant kanji to modern kanji conversion
        self.variant_kanji_map = {
            # Based on external context provided
            '國': '国', '龍': '竜', '廣': '広', '澤': '沢', '濱': '浜',
            '櫻': '桜', '驛': '駅', '舊': '旧', '學': '学', '當': '当',
            '嶌': '島', '埜': '野', '邊': '辺',
        }
        
        # Katakana normalization
        self.katakana_variants = {
            'ヶ': 'ケ', 'ヵ': 'カ',
        }
        
        # Symbol normalization for address parsing
        self.symbol_normalization = {
            '～': '-', '〜': '-', 'の': '-', 'ノ': '-', '・': '-',
            '－': '-', '―': '-', '「': '(', '」': ')',
        }
        
        # Prefecture abbreviation mapping
        self.prefecture_abbreviations = {
            '東京': '東京都',
            '大阪': '大阪府', 
            '京都': '京都府',
        }
        
        # Unique city mappings for auto-completion
        self.unique_city_mappings = {
            '札幌市': '北海道',
            '仙台市': '宮城県',
            '横浜市': '神奈川県',
            '名古屋市': '愛知県',
            '京都市': '京都府',
            '大阪市': '大阪府',
            '神戸市': '兵庫県',
            '福岡市': '福岡県',
        }
    
    def normalize_address(self, address: str) -> Dict:
        """Main method to normalize Japanese address following professional standards"""
        original_address = address
        normalized_address = address
        applied_rules = []
        confidence_score = 0
        
        # Step 1: Character width normalization (highest priority)
        normalized_address = self._normalize_character_width(normalized_address)
        
        # Step 2: Symbol normalization
        normalized_address = self._normalize_symbols(normalized_address)
        
        # Step 3: Variant kanji normalization
        normalized_address = self._normalize_variant_kanji(normalized_address)
        
        # Step 4: Katakana normalization
        normalized_address = self._normalize_katakana(normalized_address)
        
        # Step 5: Number normalization (kanji to arabic)
        normalized_address = self._normalize_address_numbers(normalized_address)
        
        # Step 6: Apply database normalization rules
        normalized_address, rules_applied = self._apply_normalization_rules(normalized_address)
        applied_rules.extend(rules_applied)
        
        # Step 7: Extract and normalize components
        components = self._extract_address_components(normalized_address)
        
        # Step 8: Auto-complete missing prefecture
        components = self._auto_complete_prefecture(components)
        
        # Step 9: Match against database
        postal_code_match = self._find_postal_code_match(components)
        prefecture_match = self._find_prefecture_match(components)
        city_match = self._find_city_match(components, prefecture_match)
        
        # Step 10: Calculate confidence score
        confidence_score = self._calculate_confidence_score(
            components, postal_code_match, prefecture_match, city_match
        )
        
        # Step 11: Generate suggestions
        suggestions = self._generate_suggestions(components, prefecture_match, city_match)
        
        # Step 12: Log the normalization
        self._log_normalization(
            original_address,
            normalized_address,
            confidence_score,
            postal_code_match,
            prefecture_match,
            city_match,
            applied_rules
        )
        
        return {
            "original_address": original_address,
            "normalized_address": normalized_address,
            "confidence_score": confidence_score,
            "components": components,
            "matches": {
                "postal_code": postal_code_match.code if postal_code_match else None,
                "prefecture": prefecture_match.name_kanji if prefecture_match else None,
                "city": city_match.name_kanji if city_match else None
            },
            "suggestions": suggestions,
            "applied_rules": ["character_width", "symbol_normalization", "variant_kanji", "katakana", "number_normalization"] + [rule.rule_type for rule in applied_rules]
        }
    
    def _normalize_character_width(self, address: str) -> str:
        """Normalize full-width characters to half-width (numbers, English, symbols)"""
        normalized = address
        for fullwidth, halfwidth in self.fullwidth_to_halfwidth.items():
            normalized = normalized.replace(fullwidth, halfwidth)
        return normalized
    
    def _normalize_symbols(self, address: str) -> str:
        """Normalize various symbols to standard forms"""
        normalized = address
        for symbol, replacement in self.symbol_normalization.items():
            normalized = normalized.replace(symbol, replacement)
        return normalized
    
    def _normalize_variant_kanji(self, address: str) -> str:
        """Convert variant/old kanji to modern standard forms"""
        normalized = address
        for variant, standard in self.variant_kanji_map.items():
            normalized = normalized.replace(variant, standard)
        return normalized
    
    def _normalize_katakana(self, address: str) -> str:
        """Normalize katakana variants"""
        normalized = address
        for variant, standard in self.katakana_variants.items():
            normalized = normalized.replace(variant, standard)
        return normalized
    
    def _normalize_address_numbers(self, address: str) -> str:
        """Convert kanji numbers to Arabic numerals in address context"""
        normalized = address
        
        # Only convert kanji numbers that appear before 丁目, 番, 号, etc.
        address_number_pattern = r'([一二三四五六七八九十]+)(?=丁目|番|号|番地|条|線)'
        
        def replace_kanji_number(match):
            kanji_num = match.group(1)
            if kanji_num in self.kanji_to_number:
                return self.kanji_to_number[kanji_num]
            return self._convert_complex_kanji_number(kanji_num)
        
        normalized = re.sub(address_number_pattern, replace_kanji_number, normalized)
        return normalized
    
    def _convert_complex_kanji_number(self, kanji_str: str) -> str:
        """Convert complex kanji numbers like 二十三 -> 23"""
        # Simple implementation for common patterns
        if '十' in kanji_str:
            if kanji_str.startswith('十'):
                # 十一, 十二, etc.
                if len(kanji_str) > 1:
                    unit = kanji_str[1]
                    if unit in self.kanji_to_number:
                        return str(10 + int(self.kanji_to_number[unit]))
                return '10'
            else:
                # 二十, 三十, etc.
                ten_digit = kanji_str[0]
                if ten_digit in self.kanji_to_number and len(kanji_str) == 2:
                    return str(int(self.kanji_to_number[ten_digit]) * 10)
                elif len(kanji_str) == 3:  # 二十一, etc.
                    ten_digit = kanji_str[0]
                    unit_digit = kanji_str[2]
                    if ten_digit in self.kanji_to_number and unit_digit in self.kanji_to_number:
                        return str(int(self.kanji_to_number[ten_digit]) * 10 + int(self.kanji_to_number[unit_digit]))
        
        return kanji_str  # Return original if can't convert
    
    def _extract_address_components(self, address: str) -> Dict:
        """Extract components from Japanese address using enhanced patterns"""
        # Pre-process address for the new normalization rules
        preprocessed_address = self._apply_enhanced_preprocessing(address)
        
        components = {
            "postal_code": None,
            "prefecture": None,
            "city": None,
            "town_area": None,
            "building_number": None,
            "building_name": None,
            "room_number": None,
            "full_text": preprocessed_address
        }
        
        # Extract postal code (7 digits with optional hyphen or 〒 symbol)
        postal_patterns = [
            r'〒?(\d{3}-?\d{4})',
            r'郵便番号[：:\s]*(\d{3}-?\d{4})'
        ]
        for pattern in postal_patterns:
            match = re.search(pattern, address)
            if match:
                components["postal_code"] = match.group(1).replace("-", "")
                break
        
        # Extract prefecture using comprehensive patterns
        prefecture_patterns = [
            r'(北海道)',
            r'([^都府県]{1,4}[都府県])',
            r'(東京|大阪|京都)(?![都府県])',  # Handle abbreviations
        ]
        
        for pattern in prefecture_patterns:
            match = re.search(pattern, address)
            if match:
                pref_name = match.group(1)
                # Handle abbreviations
                if pref_name in self.prefecture_abbreviations:
                    components["prefecture"] = self.prefecture_abbreviations[pref_name]
                else:
                    components["prefecture"] = pref_name
                break
        
        # Extract city/ward with enhanced patterns
        city_patterns = [
            # Tokyo 23 wards
            r'(千代田区|中央区|港区|新宿区|文京区|台東区|墨田区|江東区|品川区|目黒区|大田区|世田谷区|渋谷区|中野区|杉並区|豊島区|北区|荒川区|板橋区|練馬区|足立区|葛飾区|江戸川区)',
            # Designated cities with wards
            r'([^市区町村]+市)([^区町村]+区)',
            # Regular cities
            r'([^市区町村]{1,20}[市区町村])'
        ]
        
        for pattern in city_patterns:
            match = re.search(pattern, address)
            if match:
                if len(match.groups()) == 2:
                    # Designated city with ward
                    components["city"] = match.group(1) + match.group(2)
                else:
                    components["city"] = match.group(1)
                break
        
        # Extract town/area with enhanced patterns
        town_patterns = [
            # Kyoto street address pattern
            r'(.+通)(.+)(上る|下る|東入る|西入る)(.*)',
            # Hokkaido jo/sen/go system
            r'(.+)([0-9]+条)([0-9]+線)([0-9]+号)',
            # General town patterns
            r'([^丁目町字]{1,20})(丁目|町|字|大字|小字)'
        ]
        
        for pattern in town_patterns:
            match = re.search(pattern, address)
            if match:
                if '通' in match.group(0):  # Kyoto pattern
                    components["town_area"] = match.group(0)
                elif '条' in match.group(0):  # Hokkaido pattern
                    components["town_area"] = match.group(0)
                else:
                    components["town_area"] = match.group(1) + match.group(2)
                break
        
        # Extract building numbers with enhanced patterns
        number_patterns = [
            r'(\d+)丁目(\d+)番(\d+)号',  # 1丁目2番3号
            r'(\d+)-(\d+)-(\d+)',        # 1-2-3
            r'(\d+)番(\d+)号',           # 1番2号
            r'(\d+)番地(\d+)',           # 1番地2
            r'(\d+)の(\d+)',             # 1の2
            r'(\d+)番',                  # 1番
            r'(\d+)',                    # Just number
        ]
        
        for pattern in number_patterns:
            matches = re.findall(pattern, address)
            if matches:
                if isinstance(matches[0], tuple):
                    components["building_number"] = '-'.join(matches[0])
                else:
                    components["building_number"] = matches[-1]
                break
        
        # Extract building name
        building_patterns = [
            r'([^0-9\s]+(?:ビル|マンション|アパート|ハイツ|コーポ|ハイム|タワー|プラザ|センター|会館|ホール|館|荘))',
        ]
        
        for pattern in building_patterns:
            match = re.search(pattern, address)
            if match:
                components["building_name"] = match.group(1)
                break
        
        # Extract room number
        room_patterns = [
            r'(\d+)号室?',
            r'(\d+)番室?',
            r'Room(\d+)',
            r'No\.?(\d+)',
        ]
        
        for pattern in room_patterns:
            match = re.search(pattern, address)
            if match:
                components["room_number"] = match.group(1)
                break
        
        return components
    
    def _auto_complete_prefecture(self, components: Dict) -> Dict:
        """Auto-complete missing prefecture based on unique city names"""
        if not components.get("prefecture") and components.get("city"):
            city_name = components["city"]
            if city_name in self.unique_city_mappings:
                components["prefecture"] = self.unique_city_mappings[city_name]
        
        return components
    
    def _load_normalization_rules(self) -> List[NormalizationRule]:
        """Load active normalization rules ordered by priority"""
        return self.db.query(NormalizationRule)\
            .filter(NormalizationRule.is_active == True)\
            .order_by(NormalizationRule.priority.desc())\
            .all()
    
    def _apply_normalization_rules(self, address: str) -> Tuple[str, List[NormalizationRule]]:
        """Apply database normalization rules to the address (both simple replacement and regex)"""
        normalized = address
        applied_rules = []
        
        for rule in self.normalization_rules:
            # Check if the pattern looks like a regex (contains regex metacharacters)
            if any(char in rule.pattern for char in ['(', ')', '\\', '[', ']', '?', '*', '+', '^', '$']):
                # Handle as regex pattern
                if re.search(rule.pattern, normalized):
                    old_normalized = normalized
                    normalized = re.sub(rule.pattern, rule.replacement, normalized)
                    if old_normalized != normalized:
                        applied_rules.append(rule)
            else:
                # Handle as simple string replacement
                if rule.pattern in normalized:
                    normalized = normalized.replace(rule.pattern, rule.replacement)
                    applied_rules.append(rule)
                
        return normalized, applied_rules
    
    def _apply_enhanced_preprocessing(self, address: str) -> str:
        """Apply enhanced preprocessing for specific normalization rules"""
        processed = address
        
        # Rule 1: Handle comma-separated addresses (keep only part before comma)
        comma_pattern = r'^([^,，]+)[,，].*$'
        comma_match = re.search(comma_pattern, processed)
        if comma_match:
            processed = comma_match.group(1).strip()
        
        # Rule 2: Remove common suffixes after address numbers
        suffix_patterns = [
            r'(\d+[-－]\d+[-－]\d+)\s*(他|等|など|その他|付近|一帯)\b',
            r'(\d+[-－]\d+)\s*(他|等|など|その他|付近|一帯)\b',
            r'(\d+)\s*(他|等|など|その他|付近|一帯)\b'
        ]
        
        for pattern in suffix_patterns:
            if re.search(pattern, processed):
                processed = re.sub(pattern, r'\1', processed)
                break
        
        # Rule 3: Apply address format normalization (including 丁目番地)
        format_mappings = {
            r'(\d+)丁目(\d+)番地': r'\1-\2',  # NEW: Handle 丁目番地 pattern
            r'(\d+)丁目(\d+)番(\d+)号': r'\1-\2-\3',
            r'(\d+)番地(\d+)号': r'\1-\2',
            r'(\d+)番(\d+)': r'\1-\2',
            r'(\d+)の(\d+)の(\d+)': r'\1-\2-\3',
            r'(\d+)の(\d+)': r'\1-\2',
        }
        
        for pattern, replacement in format_mappings.items():
            if re.search(pattern, processed):
                processed = re.sub(pattern, replacement, processed)
        
        return processed
    
    def _find_postal_code_match(self, components: Dict) -> Optional[PostalCode]:
        """Find postal code match in database"""
        if not components.get("postal_code"):
            return None
            
        return self.db.query(PostalCode)\
            .filter(PostalCode.code == components["postal_code"])\
            .first()
    
    def _find_prefecture_match(self, components: Dict) -> Optional[Prefecture]:
        """Find prefecture match in database with enhanced matching"""
        if not components.get("prefecture"):
            return None
            
        prefecture_name = components["prefecture"]
        
        # Try exact match first
        match = self.db.query(Prefecture)\
            .filter(Prefecture.name_kanji == prefecture_name)\
            .first()
            
        if match:
            return match
            
        # Try fuzzy matching with different forms
        matches = self.db.query(Prefecture)\
            .filter(
                (Prefecture.name_hiragana.contains(jaconv.kata2hira(prefecture_name))) |
                (Prefecture.name_katakana.contains(jaconv.hira2kata(prefecture_name))) |
                (Prefecture.name_kanji.contains(prefecture_name))
            )\
            .all()
            
        return matches[0] if matches else None
    
    def _find_city_match(self, components: Dict, prefecture: Optional[Prefecture]) -> Optional[City]:
        """Find city match in database with enhanced matching"""
        if not components.get("city"):
            return None
            
        city_name = components["city"]
        query = self.db.query(City)
        
        if prefecture:
            query = query.filter(City.prefecture_id == prefecture.id)
            
        # Try exact match first
        match = query.filter(City.name_kanji == city_name).first()
        if match:
            return match
            
        # Try partial matching
        matches = query.filter(
            (City.name_kanji.contains(city_name)) |
            (City.name_hiragana.contains(jaconv.kata2hira(city_name))) |
            (City.name_katakana.contains(jaconv.hira2kata(city_name)))
        ).all()
        
        return matches[0] if matches else None
    
    def _calculate_confidence_score(
        self, 
        components: Dict, 
        postal_code_match: Optional[PostalCode],
        prefecture_match: Optional[Prefecture],
        city_match: Optional[City]
    ) -> int:
        """Calculate confidence score (0-100) with enhanced scoring"""
        score = 0
        
        if postal_code_match:
            score += 40
            
        if prefecture_match:
            score += 30
            
        if city_match:
            score += 20
            
        if components.get("town_area"):
            score += 5
            
        if components.get("building_number"):
            score += 5
            
        return min(score, 100)
    
    def _generate_suggestions(
        self,
        components: Dict,
        prefecture_match: Optional[Prefecture],
        city_match: Optional[City]
    ) -> List[Dict]:
        """Generate address suggestions with enhanced logic"""
        suggestions = []
        
        # If we have prefecture but no city, suggest cities in that prefecture
        if prefecture_match and not city_match:
            cities = self.db.query(City)\
                .filter(City.prefecture_id == prefecture_match.id)\
                .limit(5)\
                .all()
                
            for city in cities:
                suggestion = {
                    "type": "city_suggestion",
                    "text": f"{prefecture_match.name_kanji}{city.name_kanji}",
                    "confidence": 70
                }
                suggestions.append(suggestion)
                
        # If we have postal code match, suggest the full address from postal code data
        if components.get("postal_code"):
            postal_matches = self.db.query(PostalCode)\
                .filter(PostalCode.code == components["postal_code"])\
                .limit(3)\
                .all()
                
            for postal_match in postal_matches:
                suggestion_text = ""
                if postal_match.prefecture:
                    suggestion_text += postal_match.prefecture.name_kanji
                if postal_match.city:
                    suggestion_text += postal_match.city.name_kanji
                if postal_match.town_area_kanji:
                    suggestion_text += postal_match.town_area_kanji
                    
                suggestion = {
                    "type": "postal_code_suggestion",
                    "text": suggestion_text,
                    "postal_code": postal_match.code,
                    "confidence": 90
                }
                suggestions.append(suggestion)
                
        return suggestions
    
    def _log_normalization(
        self,
        original_address: str,
        normalized_address: str,
        confidence_score: int,
        postal_code_match: Optional[PostalCode],
        prefecture_match: Optional[Prefecture],
        city_match: Optional[City],
        applied_rules: List[NormalizationRule]
    ):
        """Log the normalization process"""
        log_entry = AddressNormalizationLog(
            original_address=original_address,
            normalized_address=normalized_address,
            confidence_score=confidence_score,
            postal_code_matched=postal_code_match.code if postal_code_match else None,
            prefecture_matched=prefecture_match.name_kanji if prefecture_match else None,
            city_matched=city_match.name_kanji if city_match else None,
            normalization_rules_applied=json.dumps([
                {
                    "rule_type": rule.rule_type,
                    "pattern": rule.pattern,
                    "replacement": rule.replacement
                } for rule in applied_rules
            ])
        )
        
        self.db.add(log_entry)
        self.db.commit()


def normalize_japanese_address_enhanced(address: str, db: Session) -> Dict:
    """Convenience function to normalize a Japanese address using enhanced rules"""
    normalizer = EnhancedJapaneseAddressNormalizer(db)
    return normalizer.normalize_address(address)
