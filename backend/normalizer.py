import re
import jaconv
from sqlalchemy.orm import Session
from models import Prefecture, City, PostalCode, NormalizationRule, AddressNormalizationLog
from typing import List, Dict, Optional, Tuple
import json

class TempRule:
    """Temporary rule class for dynamically generated rules"""
    def __init__(self, rule_type: str, pattern: str, replacement: str):
        self.rule_type = rule_type
        self.pattern = pattern
        self.replacement = replacement

class JapaneseAddressNormalizer:
    def __init__(self, db: Session):
        self.db = db
        self.normalization_rules = self._load_normalization_rules()
        
    def _load_normalization_rules(self) -> List[NormalizationRule]:
        """Load active normalization rules ordered by priority"""
        return self.db.query(NormalizationRule)\
            .filter(NormalizationRule.is_active == True)\
            .order_by(NormalizationRule.priority.desc())\
            .all()
    
    def normalize_address(self, address: str) -> Dict:
        """Main method to normalize Japanese address"""
        original_address = address
        normalized_address = address
        applied_rules = []
        confidence_score = 0
        
        # Step 1: Apply basic normalization rules
        normalized_address, rules_applied = self._apply_normalization_rules(normalized_address)
        applied_rules.extend(rules_applied)
        
        # Step 2: Extract and normalize components
        components = self._extract_address_components(normalized_address)
        
        # Step 3: Match against database
        postal_code_match = self._find_postal_code_match(components)
        prefecture_match = self._find_prefecture_match(components)
        city_match = self._find_city_match(components, prefecture_match)
        
        # Step 4: Apply prefecture completion if missing
        if not prefecture_match and city_match:
            prefecture_match = self._complete_prefecture(components, city_match)
            
        # Step 5: Calculate confidence score
        confidence_score = self._calculate_confidence_score(
            components, postal_code_match, prefecture_match, city_match
        )
        
        # Step 5: Generate suggestions
        suggestions = self._generate_suggestions(components, prefecture_match, city_match)
        
        # Step 6: Log the normalization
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
            "applied_rules": [rule.rule_type for rule in applied_rules]
        }
    
    def _apply_normalization_rules(self, address: str) -> Tuple[str, List[NormalizationRule]]:
        """Apply normalization rules to the address"""
        normalized = address
        applied_rules = []
        
        # Step 1: Apply kanji number conversion first (context-aware)
        normalized, kanji_rules = self._convert_kanji_numbers(normalized)
        applied_rules.extend(kanji_rules)
        
        # Step 2: Apply database rules (both simple replacement and regex)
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
                
        # Step 3: Apply address format standardization
        normalized, format_rules = self._standardize_address_format(normalized)
        applied_rules.extend(format_rules)
                
        return normalized, applied_rules
    
    def _convert_kanji_numbers(self, address: str) -> Tuple[str, List]:
        """Convert kanji numbers to Arabic numbers with context awareness"""
        normalized = address
        applied_rules = []
        
        # Kanji number mappings
        kanji_numbers = {
            '一': '1', '二': '2', '三': '3', '四': '4', '五': '5',
            '六': '6', '七': '7', '八': '8', '九': '9', '十': '10',
            '十一': '11', '十二': '12', '十三': '13', '十四': '14', '十五': '15',
            '十六': '16', '十七': '17', '十八': '18', '十九': '19', '二十': '20',
            '二十一': '21', '二十二': '22', '二十三': '23', '二十四': '24', '二十五': '25',
            '二十六': '26', '二十七': '27', '二十八': '28', '二十九': '29', '三十': '30'
        }
        
        # Context patterns where kanji numbers should be converted
        context_patterns = [
            r'([一二三四五六七八九十]+)(丁目)',
            r'([一二三四五六七八九十]+)(番)',
            r'([一二三四五六七八九十]+)(号)',
            r'([一二三四五六七八九十]+)(条)',  # Hokkaido
            r'([一二三四五六七八九十]+)(線)',  # Hokkaido
        ]
        
        for pattern in context_patterns:
            matches = re.finditer(pattern, normalized)
            for match in matches:
                kanji_num = match.group(1)
                suffix = match.group(2)
                if kanji_num in kanji_numbers:
                    old_text = f"{kanji_num}{suffix}"
                    new_text = f"{kanji_numbers[kanji_num]}{suffix}"
                    normalized = normalized.replace(old_text, new_text)
                    applied_rules.append(TempRule("kanji_number", old_text, new_text))
                    
        return normalized, applied_rules
    
    def _standardize_address_format(self, address: str) -> Tuple[str, List]:
        """Standardize address formatting according to rules"""
        normalized = address
        applied_rules = []
        
        # Step 1: Handle comma-separated addresses (keep only part before comma)
        comma_pattern = r'^([^,，]+)[,，].*$'
        comma_match = re.search(comma_pattern, normalized)
        if comma_match:
            old_normalized = normalized
            normalized = comma_match.group(1).strip()
            if old_normalized != normalized:
                applied_rules.append(TempRule("comma_handling", "comma_separation", "removed_after_comma"))
        
        # Step 2: Remove common suffixes after address numbers
        suffix_patterns = [
            r'(\d+[-－]\d+[-－]\d+)\s*(他|等|など|その他|付近|一帯)\b',
            r'(\d+[-－]\d+)\s*(他|等|など|その他|付近|一帯)\b',
            r'(\d+)\s*(他|等|など|その他|付近|一帯)\b'
        ]
        
        for pattern in suffix_patterns:
            if re.search(pattern, normalized):
                old_normalized = normalized
                normalized = re.sub(pattern, r'\1', normalized)
                if old_normalized != normalized:
                    applied_rules.append(TempRule("suffix_removal", pattern, "removed_suffix"))
                    break
        
        # Step 3: 番地表記統一ルール (Address format standardization)
        format_mappings = {
            r'(\d+)丁目(\d+)番(\d+)号': r'\1-\2-\3',
            r'(\d+)丁目(\d+)番地': r'\1-\2',  # NEW: Handle 丁目番地 pattern
            r'(\d+)番地(\d+)号': r'\1-\2',
            r'(\d+)番(\d+)': r'\1-\2',
            r'(\d+)の(\d+)の(\d+)': r'\1-\2-\3',
            r'(\d+)の(\d+)': r'\1-\2',
        }
        
        for pattern, replacement in format_mappings.items():
            if re.search(pattern, normalized):
                old_normalized = normalized
                normalized = re.sub(pattern, replacement, normalized)
                if old_normalized != normalized:
                    applied_rules.append(TempRule("address_format", pattern, "standardization"))
                    
        return normalized, applied_rules
    
    def _extract_address_components(self, address: str) -> Dict:
        """Extract components from Japanese address with advanced patterns"""
        components = {
            "postal_code": None,
            "prefecture": None,
            "city": None,
            "town_area": None,
            "building_number": None,
            "building_name": None,
            "room_number": None,
            "full_text": address
        }
        
        # Extract postal code (7 digits with optional hyphen, postal mark)
        postal_patterns = [
            r'〒\s*(\d{3}-?\d{4})',
            r'(\d{3}-\d{4})',
            r'(\d{7})'
        ]
        
        for pattern in postal_patterns:
            match = re.search(pattern, address)
            if match:
                components["postal_code"] = match.group(1).replace("-", "")
                break
            
        # Extract prefecture with advanced patterns
        prefecture_patterns = [
            r'(北海道)',
            r'([^都府県]{2,3}[都府県])',  # 2-3 chars + suffix
            # Handle abbreviations
            r'(東京)(?!都)',  # 東京 without 都
            r'(大阪)(?!府)',  # 大阪 without 府  
            r'(京都)(?!府)',  # 京都 without 府
        ]
        
        for pattern in prefecture_patterns:
            match = re.search(pattern, address)
            if match:
                pref_name = match.group(1)
                # Add missing suffix for abbreviations
                if pref_name == "東京":
                    pref_name = "東京都"
                elif pref_name == "大阪":
                    pref_name = "大阪府"
                elif pref_name == "京都":
                    pref_name = "京都府"
                components["prefecture"] = pref_name
                break
                
        # Extract city with advanced patterns
        city_patterns = [
            # 3.2.1 政令指定都市の区
            r'(札幌市|仙台市|さいたま市|千葉市|横浜市|川崎市|相模原市|新潟市|静岡市|浜松市|名古屋市|京都市|大阪市|堺市|神戸市|岡山市|広島市|北九州市|福岡市|熊本市)([中央区|北区|東区|西区|南区|港区|鶴見区|神奈川区|西区|中区|南区|保土ヶ谷区|磯子区|金沢区|港北区|戸塚区|港南区|旭区|緑区|瀬谷区|栄区|泉区|青葉区|都筑区|早良区|城南区|博多区|中央区|東区|西区|南区]+)',
            
            # 3.2.2 東京23区
            r'(千代田区|中央区|港区|新宿区|文京区|台東区|墨田区|江東区|品川区|目黒区|大田区|世田谷区|渋谷区|中野区|杉並区|豊島区|北区|荒川区|板橋区|練馬区|足立区|葛飾区|江戸川区)',
            
            # 3.2.3 一般的な市区町村
            r'([^市区町村]{1,20}[市区町村])'
        ]
        
        for pattern in city_patterns:
            match = re.search(pattern, address)
            if match:
                if len(match.groups()) == 2:  # Designated city + ward
                    components["city"] = f"{match.group(1)}{match.group(2)}"
                else:
                    components["city"] = match.group(1)
                break
                
        # Extract town/area with advanced patterns
        town_patterns = [
            # 3.3.2 京都の通り名パターン
            r'([^通]+通)([^上下東西入]+)(上る|下る|東入る|西入る)([^0-9]+)',
            
            # 3.3.3 北海道の条・線・号システム
            r'([^0-9]+)(\d+条)(\d+丁目)',
            r'([^0-9]+)(\d+線)(\d+号)',
            
            # 3.3.1 基本パターン
            r'([^0-9丁目番号条線]{1,20})(丁目|町|字|大字|小字|条|線|区)',
        ]
        
        for pattern in town_patterns:
            match = re.search(pattern, address)
            if match:
                if len(match.groups()) == 4:  # Kyoto pattern
                    components["town_area"] = f"{match.group(1)}{match.group(2)}{match.group(3)}{match.group(4)}"
                elif len(match.groups()) == 3:  # Hokkaido or other 3-part
                    components["town_area"] = f"{match.group(1)}{match.group(2)}{match.group(3)}"
                else:
                    components["town_area"] = f"{match.group(1)}{match.group(2)}"
                break
            
        # Extract building numbers with improved patterns
        number_patterns = [
            r'(\d+[-－]\d+[-－]\d+)',  # 1-2-3
            r'(\d+[-－]\d+)',         # 1-2
            r'(\d+)(?=\s|$|[^0-9])'   # Single number
        ]
        
        for pattern in number_patterns:
            matches = re.findall(pattern, address)
            if matches:
                components["building_number"] = matches[-1]  # Take the last number found
                break
                
        # Extract building name
        building_patterns = [
            r'([^0-9]+)(ビル|マンション|アパート|ハイツ|コーポ|ハイム|タワー|プラザ|センター|会館|ホール|館|荘)',
            r'([A-Za-z][A-Za-z0-9\s]+)(ビル|マンション|アパート)'
        ]
        
        for pattern in building_patterns:
            match = re.search(pattern, address)
            if match:
                components["building_name"] = f"{match.group(1)}{match.group(2)}"
                break
                
        # Extract room number
        room_patterns = [
            r'(\d+)号室',
            r'(\d+)号',
            r'Room\s*(\d+)',
            r'No\.?\s*(\d+)',
            r'(\d+)F',
            r'(\d+)階'
        ]
        
        for pattern in room_patterns:
            match = re.search(pattern, address)
            if match:
                components["room_number"] = match.group(1)
                break
            
        return components
    
    def _find_postal_code_match(self, components: Dict) -> Optional[PostalCode]:
        """Find postal code match in database"""
        if not components.get("postal_code"):
            return None
            
        return self.db.query(PostalCode)\
            .filter(PostalCode.code == components["postal_code"])\
            .first()
    
    def _find_prefecture_match(self, components: Dict) -> Optional[Prefecture]:
        """Find prefecture match in database with comprehensive variant normalization"""
        if not components.get("prefecture"):
            return None
            
        prefecture_name = components["prefecture"]
        
        # Try exact match first
        match = self.db.query(Prefecture)\
            .filter(Prefecture.name_kanji == prefecture_name)\
            .first()
            
        if match:
            return match
            
        # Try common abbreviations and misspellings
        variant_mappings = {
            # Abbreviations
            "東京": "東京都",
            "大阪": "大阪府", 
            "京都": "京都府",
            # Common misspellings/variants
            "ちばけん": "千葉県",
            "ちば": "千葉県",
            "さいたまけん": "埼玉県",
            "さいたま": "埼玉県",
            "かながわけん": "神奈川県",
            "かながわ": "神奈川県",
            "しずおかけん": "静岡県",
            "しずおか": "静岡県",
            "あいちけん": "愛知県",
            "あいち": "愛知県",
            "ふくおかけん": "福岡県",
            "ふくおか": "福岡県",
            # Katakana variants
            "トウキョウト": "東京都",
            "トウキョウ": "東京都",
            "オオサカフ": "大阪府",
            "オオサカ": "大阪府",
            "ホッカイドウ": "北海道",
            "ホッカイド": "北海道",
        }
        
        # Check variants
        if prefecture_name in variant_mappings:
            canonical_name = variant_mappings[prefecture_name]
            match = self.db.query(Prefecture)\
                .filter(Prefecture.name_kanji == canonical_name)\
                .first()
            if match:
                return match
                
        # Try fuzzy matching with different forms (hiragana/katakana)
        matches = self.db.query(Prefecture)\
            .filter(
                (Prefecture.name_hiragana.contains(jaconv.kata2hira(prefecture_name))) |
                (Prefecture.name_katakana.contains(jaconv.hira2kata(prefecture_name))) |
                (Prefecture.name_kanji.contains(prefecture_name))
            )\
            .all()
            
        return matches[0] if matches else None
    
    def _find_city_match(self, components: Dict, prefecture: Optional[Prefecture]) -> Optional[City]:
        """Find city match in database with disambiguation"""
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
            
        # If no prefecture specified, try to disambiguate same-name cities
        if not prefecture:
            return self._disambiguate_city(city_name, components)
            
        # Try partial matching within prefecture
        matches = query.filter(
            (City.name_kanji.contains(city_name)) |
            (City.name_hiragana.contains(jaconv.kata2hira(city_name))) |
            (City.name_katakana.contains(jaconv.hira2kata(city_name)))
        ).all()
        
        return matches[0] if matches else None
    
    def _disambiguate_city(self, city_name: str, components: Dict) -> Optional[City]:
        """Disambiguate same-name cities using context"""
        # Get all cities with this name
        cities = self.db.query(City).filter(City.name_kanji == city_name).all()
        
        if len(cities) <= 1:
            return cities[0] if cities else None
            
        # Known disambiguation patterns for common same-name cities
        disambiguation_rules = {
            "府中市": {
                "東京都": ["多摩", "武蔵", "府中"],
                "広島県": ["安芸", "広島"]
            },
            "伊達市": {
                "北海道": ["胆振", "室蘭"],
                "福島県": ["伊達", "福島"]
            },
            "大和市": {
                "神奈川県": ["相模", "藤沢"],
                "奈良県": ["奈良", "大和"]
            }
        }
        
        if city_name in disambiguation_rules:
            rules = disambiguation_rules[city_name]
            town_area = components.get("town_area", "")
            full_text = components.get("full_text", "")
            
            for pref_name, keywords in rules.items():
                if any(keyword in full_text or keyword in town_area for keyword in keywords):
                    # Find the prefecture and then the city
                    prefecture = self.db.query(Prefecture).filter(
                        Prefecture.name_kanji == pref_name
                    ).first()
                    if prefecture:
                        city = next((c for c in cities if c.prefecture_id == prefecture.id), None)
                        if city:
                            return city
                            
        # If no disambiguation possible, return the first match
        return cities[0]
    
    def _complete_prefecture(self, components: Dict, city_match: City) -> Optional[Prefecture]:
        """Complete prefecture information for unique cities"""
        if not city_match:
            return None
            
        # Get prefecture from city match
        return self.db.query(Prefecture).filter(
            Prefecture.id == city_match.prefecture_id
        ).first()
    
    def _calculate_confidence_score(
        self, 
        components: Dict, 
        postal_code_match: Optional[PostalCode],
        prefecture_match: Optional[Prefecture],
        city_match: Optional[City]
    ) -> int:
        """Calculate confidence score (0-100)"""
        score = 0
        
        if postal_code_match:
            score += 40
            
        if prefecture_match:
            score += 25
            
        if city_match:
            score += 25
            
        if components.get("building_number"):
            score += 10
            
        return min(score, 100)
    
    def _generate_suggestions(
        self,
        components: Dict,
        prefecture_match: Optional[Prefecture],
        city_match: Optional[City]
    ) -> List[Dict]:
        """Generate address suggestions"""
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
                    "confidence": 85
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

def normalize_japanese_address(address: str, db: Session) -> Dict:
    """Convenience function to normalize a Japanese address"""
    normalizer = JapaneseAddressNormalizer(db)
    return normalizer.normalize_address(address)
