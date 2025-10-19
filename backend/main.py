from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import List, Optional
import os

from database import get_db, create_tables
from models import Prefecture, City, PostalCode
from normalizer import normalize_japanese_address
from data_loader import initialize_data

app = FastAPI(title="Japanese Address Normalization API", version="1.0.0")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://frontend:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Pydantic models
class AddressRequest(BaseModel):
    address: str

class AddressResponse(BaseModel):
    original_address: str
    normalized_address: str
    confidence_score: int
    components: dict
    matches: dict
    suggestions: List[dict]
    applied_rules: List[str]

class PrefectureResponse(BaseModel):
    id: int
    code: str
    name_kanji: str
    name_hiragana: str
    name_katakana: str
    name_romaji: str

class CityResponse(BaseModel):
    id: int
    name_kanji: str
    name_hiragana: str
    name_katakana: str
    name_romaji: str
    prefecture_id: int

class PostalCodeResponse(BaseModel):
    id: int
    code: str
    prefecture_name: str
    city_name: Optional[str]
    town_area_kanji: Optional[str]
    town_area_hiragana: Optional[str]

@app.on_event("startup")
async def startup_event():
    """Initialize database and data on startup"""
    print("Starting up Japanese Address Normalization API...")
    create_tables()
    
    # Initialize data in background if not exists
    try:
        initialize_data()
    except Exception as e:
        print(f"Data initialization warning: {e}")

@app.get("/")
async def root():
    """Health check endpoint"""
    return {"message": "Japanese Address Normalization API is running"}

@app.post("/normalize", response_model=AddressResponse)
async def normalize_address(request: AddressRequest, db: Session = Depends(get_db)):
    """Normalize a Japanese address"""
    try:
        result = normalize_japanese_address(request.address, db)
        return AddressResponse(**result)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Normalization failed: {str(e)}")

@app.get("/prefectures", response_model=List[PrefectureResponse])
async def get_prefectures(db: Session = Depends(get_db)):
    """Get all prefectures"""
    prefectures = db.query(Prefecture).order_by(Prefecture.code).all()
    return [PrefectureResponse(
        id=p.id,
        code=p.code,
        name_kanji=p.name_kanji,
        name_hiragana=p.name_hiragana,
        name_katakana=p.name_katakana,
        name_romaji=p.name_romaji
    ) for p in prefectures]

@app.get("/prefectures/{prefecture_id}/cities", response_model=List[CityResponse])
async def get_cities_by_prefecture(prefecture_id: int, db: Session = Depends(get_db)):
    """Get cities by prefecture"""
    cities = db.query(City).filter(City.prefecture_id == prefecture_id).order_by(City.name_kanji).all()
    return [CityResponse(
        id=c.id,
        name_kanji=c.name_kanji,
        name_hiragana=c.name_hiragana,
        name_katakana=c.name_katakana,
        name_romaji=c.name_romaji,
        prefecture_id=c.prefecture_id
    ) for c in cities]

@app.get("/postal-codes/search")
async def search_postal_codes(
    q: Optional[str] = None,
    prefecture: Optional[str] = None,
    city: Optional[str] = None,
    limit: int = 10,
    db: Session = Depends(get_db)
):
    """Search postal codes"""
    query = db.query(PostalCode).join(Prefecture).outerjoin(City)
    
    if q:
        # Search by postal code
        query = query.filter(PostalCode.code.contains(q))
    
    if prefecture:
        query = query.filter(Prefecture.name_kanji.contains(prefecture))
    
    if city:
        query = query.filter(City.name_kanji.contains(city))
    
    postal_codes = query.limit(limit).all()
    
    return [{
        "id": pc.id,
        "code": pc.code,
        "prefecture_name": pc.prefecture.name_kanji if pc.prefecture else None,
        "city_name": pc.city.name_kanji if pc.city else None,
        "town_area_kanji": pc.town_area_kanji,
        "town_area_hiragana": pc.town_area_hiragana
    } for pc in postal_codes]

@app.get("/suggestions")
async def get_address_suggestions(
    q: str,
    type: str = "all",  # "postal_code", "prefecture", "city", or "all"
    limit: int = 5,
    db: Session = Depends(get_db)
):
    """Get address suggestions based on partial input"""
    suggestions = []
    
    if type in ["postal_code", "all"]:
        # Postal code suggestions
        if q.replace("-", "").isdigit():
            postal_codes = db.query(PostalCode).join(Prefecture).outerjoin(City)\
                .filter(PostalCode.code.like(f"{q.replace('-', '')}%"))\
                .limit(limit)\
                .all()
            
            for pc in postal_codes:
                full_address = ""
                if pc.prefecture:
                    full_address += pc.prefecture.name_kanji
                if pc.city:
                    full_address += pc.city.name_kanji
                if pc.town_area_kanji:
                    full_address += pc.town_area_kanji
                    
                suggestions.append({
                    "type": "postal_code",
                    "text": full_address,
                    "postal_code": pc.code,
                    "confidence": 90
                })
    
    if type in ["prefecture", "all"]:
        # Prefecture suggestions
        prefectures = db.query(Prefecture)\
            .filter(\
                (Prefecture.name_kanji.contains(q)) |\
                (Prefecture.name_hiragana.contains(q)) |\
                (Prefecture.name_katakana.contains(q))\
            )\
            .limit(limit)\
            .all()
        
        for pref in prefectures:
            suggestions.append({
                "type": "prefecture",
                "text": pref.name_kanji,
                "confidence": 85
            })
    
    if type in ["city", "all"]:
        # City suggestions
        cities = db.query(City).join(Prefecture)\
            .filter(\
                (City.name_kanji.contains(q)) |\
                (City.name_hiragana.contains(q)) |\
                (City.name_katakana.contains(q))\
            )\
            .limit(limit)\
            .all()
        
        for city in cities:
            suggestions.append({
                "type": "city",
                "text": f"{city.prefecture.name_kanji}{city.name_kanji}",
                "confidence": 80
            })
    
    # Sort by confidence and limit results
    suggestions.sort(key=lambda x: x["confidence"], reverse=True)
    return suggestions[:limit]

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
