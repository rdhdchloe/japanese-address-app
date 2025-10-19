from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text, Boolean
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

Base = declarative_base()

class Prefecture(Base):
    __tablename__ = "prefectures"
    
    id = Column(Integer, primary_key=True, index=True)
    code = Column(String(2), unique=True, index=True)  # JIS X 0401 prefecture code
    name_kanji = Column(String(10), nullable=False)
    name_hiragana = Column(String(20), nullable=False)
    name_katakana = Column(String(20), nullable=False)
    name_romaji = Column(String(50), nullable=False)
    
    cities = relationship("City", back_populates="prefecture")
    postal_codes = relationship("PostalCode", back_populates="prefecture")

class City(Base):
    __tablename__ = "cities"
    
    id = Column(Integer, primary_key=True, index=True)
    prefecture_id = Column(Integer, ForeignKey("prefectures.id"), nullable=False)
    code = Column(String(5), index=True)  # City code
    name_kanji = Column(String(50), nullable=False)
    name_hiragana = Column(String(100), nullable=False)
    name_katakana = Column(String(100), nullable=False)
    name_romaji = Column(String(100), nullable=False)
    
    prefecture = relationship("Prefecture", back_populates="cities")
    postal_codes = relationship("PostalCode", back_populates="city")

class PostalCode(Base):
    __tablename__ = "postal_codes"
    
    id = Column(Integer, primary_key=True, index=True)
    code = Column(String(7), unique=True, index=True)  # 7-digit postal code
    prefecture_id = Column(Integer, ForeignKey("prefectures.id"), nullable=False)
    city_id = Column(Integer, ForeignKey("cities.id"), nullable=True)
    town_area_kanji = Column(String(200), nullable=True)
    town_area_hiragana = Column(String(400), nullable=True)
    town_area_katakana = Column(String(400), nullable=True)
    is_partial = Column(Boolean, default=False)  # If this postal code covers partial area
    
    prefecture = relationship("Prefecture", back_populates="postal_codes")
    city = relationship("City", back_populates="postal_codes")

class NormalizationRule(Base):
    __tablename__ = "normalization_rules"
    
    id = Column(Integer, primary_key=True, index=True)
    rule_type = Column(String(50), nullable=False)  # 'kanji_variant', 'abbreviation', 'format', etc.
    pattern = Column(String(200), nullable=False)
    replacement = Column(String(200), nullable=False)
    priority = Column(Integer, default=0)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class AddressNormalizationLog(Base):
    __tablename__ = "address_normalization_logs"
    
    id = Column(Integer, primary_key=True, index=True)
    original_address = Column(Text, nullable=False)
    normalized_address = Column(Text, nullable=False)
    confidence_score = Column(Integer, default=0)  # 0-100
    postal_code_matched = Column(String(7), nullable=True)
    prefecture_matched = Column(String(10), nullable=True)
    city_matched = Column(String(50), nullable=True)
    normalization_rules_applied = Column(Text, nullable=True)  # JSON string of applied rules
    created_at = Column(DateTime(timezone=True), server_default=func.now())
