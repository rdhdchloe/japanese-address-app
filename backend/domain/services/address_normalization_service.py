"""
Address Normalization Domain Service

Contains core business logic for Japanese address normalization.
This is a domain service because the normalization logic involves
multiple domain objects and complex business rules.
"""

import re
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass

from ..value_objects import (
    RawAddress, NormalizedAddress, PostalCode, PrefectureName, CityName,
    TownArea, BuildingNumber, BuildingName, RoomNumber, ConfidenceScore,
    NormalizationRuleType
)
from ..models import AddressComponents


@dataclass(frozen=True)
class NormalizationRule:
    """Internal normalization rule representation."""
    rule_type: NormalizationRuleType
    pattern: str
    replacement: str
    priority: int


class AddressNormalizationService:
    """
    Domain service for Japanese address normalization.
    
    This service contains the core business logic for normalizing
    Japanese addresses according to professional standards.
    """
    
    def __init__(self):
        self._initialize_normalization_mappings()
    
    def _initialize_normalization_mappings(self):
        """Initialize normalization mappings and rules."""
        
        # Character width normalization mappings
        self.fullwidth_to_halfwidth = {
            # Numbers (highest priority)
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
            '～': '~', '〜': '-', 'ー': '-', '―': '-',
        }
        
        # Kanji number conversion (for address numbers only)
        self.kanji_to_number = {
            '一': '1', '二': '2', '三': '3', '四': '4', '五': '5',
            '六': '6', '七': '7', '八': '8', '九': '9', '十': '10',
            '十一': '11', '十二': '12', '十三': '13', '十四': '14', '十五': '15',
            '十六': '16', '十七': '17', '十八': '18', '十九': '19', '二十': '20',
        }
        
        # Old/variant kanji to modern kanji conversion
        self.variant_kanji_map = {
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
    
    def normalize_address(self, raw_address: RawAddress) -> Tuple[NormalizedAddress, List[NormalizationRuleType]]:
        """
        Normalize a Japanese address according to professional standards.
        
        Args:
            raw_address: The raw address to normalize
            
        Returns:
            Tuple of normalized address and applied rule types
        """
        address_text = str(raw_address)
        applied_rules: List[NormalizationRuleType] = []
        
        # Step 1: Character width normalization (highest priority)
        address_text, rule_applied = self._normalize_character_width(address_text)
        if rule_applied:
            applied_rules.append(NormalizationRuleType.CHARACTER_WIDTH)
        
        # Step 2: Symbol normalization
        address_text, rule_applied = self._normalize_symbols(address_text)
        if rule_applied:
            applied_rules.append(NormalizationRuleType.SYMBOL_NORMALIZATION)
        
        # Step 3: Variant kanji normalization
        address_text, rule_applied = self._normalize_variant_kanji(address_text)
        if rule_applied:
            applied_rules.append(NormalizationRuleType.KANJI_VARIANT)
        
        # Step 4: Katakana normalization
        address_text, rule_applied = self._normalize_katakana(address_text)
        if rule_applied:
            applied_rules.append(NormalizationRuleType.KATAKANA_VARIANT)
        
        # Step 5: Number normalization (kanji to arabic)
        address_text, rule_applied = self._normalize_address_numbers(address_text)
        if rule_applied:
            applied_rules.append(NormalizationRuleType.NUMBER_FORMAT)
        
        return NormalizedAddress.from_string(address_text), applied_rules
    
    def extract_components(self, normalized_address: NormalizedAddress) -> AddressComponents:
        """
        Extract address components from a normalized address.
        
        Args:
            normalized_address: The normalized address to parse
            
        Returns:
            AddressComponents with extracted parts
        """
        address_text = str(normalized_address)
        raw_address = RawAddress.from_string(address_text)
        
        # Extract postal code
        postal_code = self._extract_postal_code(address_text)
        
        # Extract prefecture
        prefecture = self._extract_prefecture(address_text)
        
        # Extract city
        city = self._extract_city(address_text)
        
        # Extract town area
        town_area = self._extract_town_area(address_text)
        
        # Extract building number
        building_number = self._extract_building_number(address_text)
        
        # Extract building name
        building_name = self._extract_building_name(address_text)
        
        # Extract room number
        room_number = self._extract_room_number(address_text)
        
        return AddressComponents(
            raw_address=raw_address,
            postal_code=postal_code,
            prefecture=prefecture,
            city=city,
            town_area=town_area,
            building_number=building_number,
            building_name=building_name,
            room_number=room_number
        )
    
    def calculate_confidence_score(self, components: AddressComponents) -> ConfidenceScore:
        """
        Calculate confidence score based on extracted components.
        
        Args:
            components: The address components to evaluate
            
        Returns:
            Confidence score (0-100)
        """
        score = 0
        
        # Base score for having components
        if components.has_prefecture:
            score += 30
        if components.has_city:
            score += 25
        if components.has_postal_code:
            score += 20
        if components.has_town_area:
            score += 10
        if components.has_building_info:
            score += 10
        if components.has_room_info:
            score += 5
        
        return ConfidenceScore.from_int(min(score, 100))
    
    # Private helper methods
    
    def _normalize_character_width(self, address: str) -> Tuple[str, bool]:
        """Normalize full-width characters to half-width."""
        original = address
        normalized = address
        
        for fullwidth, halfwidth in self.fullwidth_to_halfwidth.items():
            normalized = normalized.replace(fullwidth, halfwidth)
        
        return normalized, normalized != original
    
    def _normalize_symbols(self, address: str) -> Tuple[str, bool]:
        """Normalize various symbols to standard forms."""
        original = address
        normalized = address
        
        for symbol, replacement in self.symbol_normalization.items():
            normalized = normalized.replace(symbol, replacement)
        
        return normalized, normalized != original
    
    def _normalize_variant_kanji(self, address: str) -> Tuple[str, bool]:
        """Convert variant/old kanji to modern standard forms."""
        original = address
        normalized = address
        
        for variant, standard in self.variant_kanji_map.items():
            normalized = normalized.replace(variant, standard)
        
        return normalized, normalized != original
    
    def _normalize_katakana(self, address: str) -> Tuple[str, bool]:
        """Normalize katakana variants."""
        original = address
        normalized = address
        
        for variant, standard in self.katakana_variants.items():
            normalized = normalized.replace(variant, standard)
        
        return normalized, normalized != original
    
    def _normalize_address_numbers(self, address: str) -> Tuple[str, bool]:
        """Convert kanji numbers to Arabic numerals in address context."""
        original = address
        normalized = address
        
        # Only convert kanji numbers that appear before 丁目, 番, 号, etc.
        address_number_pattern = r'([一二三四五六七八九十]+)(?=丁目|番|号|番地|条|線)'
        
        def replace_kanji_number(match):
            kanji_num = match.group(1)
            return self.kanji_to_number.get(kanji_num, kanji_num)
        
        normalized = re.sub(address_number_pattern, replace_kanji_number, normalized)
        
        return normalized, normalized != original
    
    def _extract_postal_code(self, address: str) -> Optional[PostalCode]:
        """Extract postal code from address."""
        patterns = [
            r'〒?(\d{3}-?\d{4})',
            r'郵便番号[：:\s]*(\d{3}-?\d{4})'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, address)
            if match:
                return PostalCode.from_string(match.group(1).replace("-", ""))
        
        return None
    
    def _extract_prefecture(self, address: str) -> Optional[PrefectureName]:
        """Extract prefecture from address."""
        patterns = [
            r'(北海道)',
            r'([^都府県]{1,4}[都府県])',
            r'(東京|大阪|京都)(?![都府県])',  # Handle abbreviations
        ]
        
        for pattern in patterns:
            match = re.search(pattern, address)
            if match:
                pref_name = match.group(1)
                # Handle abbreviations
                if pref_name in self.prefecture_abbreviations:
                    pref_name = self.prefecture_abbreviations[pref_name]
                return PrefectureName.from_string(pref_name)
        
        return None
    
    def _extract_city(self, address: str) -> Optional[CityName]:
        """Extract city from address."""
        patterns = [
            r'([^市区町村]{1,20}[市区町村])'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, address)
            if match:
                return CityName.from_string(match.group(1))
        
        return None
    
    def _extract_town_area(self, address: str) -> Optional[TownArea]:
        """Extract town area from address."""
        patterns = [
            r'([^丁目町字]{1,20})(丁目|町|字|大字|小字)'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, address)
            if match:
                return TownArea.from_string(match.group(1) + match.group(2))
        
        return None
    
    def _extract_building_number(self, address: str) -> Optional[BuildingNumber]:
        """Extract building number from address."""
        patterns = [
            r'(\d+)丁目(\d+)番(\d+)号',  # 1丁目2番3号
            r'(\d+)-(\d+)-(\d+)',        # 1-2-3
            r'(\d+)番(\d+)号',           # 1番2号
            r'(\d+)番地(\d+)',           # 1番地2
            r'(\d+)の(\d+)',             # 1の2
        ]
        
        for pattern in patterns:
            matches = re.findall(pattern, address)
            if matches:
                if isinstance(matches[0], tuple):
                    number = '-'.join(matches[0])
                else:
                    number = matches[-1]
                return BuildingNumber.from_string(number)
        
        return None
    
    def _extract_building_name(self, address: str) -> Optional[BuildingName]:
        """Extract building name from address."""
        pattern = r'([^0-9\s]+(?:ビル|マンション|アパート|ハイツ|コーポ|ハイム|タワー|プラザ|センター|会館|ホール|館|荘))'
        
        match = re.search(pattern, address)
        if match:
            return BuildingName.from_string(match.group(1))
        
        return None
    
    def _extract_room_number(self, address: str) -> Optional[RoomNumber]:
        """Extract room number from address."""
        patterns = [
            r'(\d+)号室?',
            r'(\d+)番室?',
            r'Room(\d+)',
            r'No\.?(\d+)',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, address, re.IGNORECASE)
            if match:
                return RoomNumber.from_string(match.group(1))
        
        return None
