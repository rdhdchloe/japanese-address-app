import csv
import os
import requests
import zipfile
import pandas as pd
from sqlalchemy.orm import Session
from models import Prefecture, City, PostalCode, NormalizationRule
from database import SessionLocal, engine, create_tables
import jaconv

class JapaneseAddressDataLoader:
    def __init__(self):
        self.data_dir = "/app/data"
        os.makedirs(self.data_dir, exist_ok=True)
        
    def download_postal_code_data(self):
        """Download latest postal code data from Japan Post"""
        print("Downloading postal code data...")
        url = "https://www.post.japanpost.jp/zipcode/dl/kogaki/zip/ken_all.zip"
        response = requests.get(url)
        
        zip_path = os.path.join(self.data_dir, "ken_all.zip")
        with open(zip_path, "wb") as f:
            f.write(response.content)
            
        # Extract CSV
        with zipfile.ZipFile(zip_path, 'r') as zip_ref:
            zip_ref.extractall(self.data_dir)
            
        print("Postal code data downloaded and extracted")
        
    def load_prefecture_data(self, db: Session):
        """Load prefecture master data"""
        print("Loading prefecture data...")
        
        # Standard Japanese prefectures with codes
        prefecture_data = [
            ("01", "北海道", "ほっかいどう", "ホッカイドウ", "Hokkaido"),
            ("02", "青森県", "あおもりけん", "アオモリケン", "Aomori"),
            ("03", "岩手県", "いわてけん", "イワテケン", "Iwate"),
            ("04", "宮城県", "みやぎけん", "ミヤギケン", "Miyagi"),
            ("05", "秋田県", "あきたけん", "アキタケン", "Akita"),
            ("06", "山形県", "やまがたけん", "ヤマガタケン", "Yamagata"),
            ("07", "福島県", "ふくしまけん", "フクシマケン", "Fukushima"),
            ("08", "茨城県", "いばらきけん", "イバラキケン", "Ibaraki"),
            ("09", "栃木県", "とちぎけん", "トチギケン", "Tochigi"),
            ("10", "群馬県", "ぐんまけん", "グンマケン", "Gunma"),
            ("11", "埼玉県", "さいたまけん", "サイタマケン", "Saitama"),
            ("12", "千葉県", "ちばけん", "チバケン", "Chiba"),
            ("13", "東京都", "とうきょうと", "トウキョウト", "Tokyo"),
            ("14", "神奈川県", "かながわけん", "カナガワケン", "Kanagawa"),
            ("15", "新潟県", "にいがたけん", "ニイガタケン", "Niigata"),
            ("16", "富山県", "とやまけん", "トヤマケン", "Toyama"),
            ("17", "石川県", "いしかわけん", "イシカワケン", "Ishikawa"),
            ("18", "福井県", "ふくいけん", "フクイケン", "Fukui"),
            ("19", "山梨県", "やまなしけん", "ヤマナシケン", "Yamanashi"),
            ("20", "長野県", "ながのけん", "ナガノケン", "Nagano"),
            ("21", "岐阜県", "ぎふけん", "ギフケン", "Gifu"),
            ("22", "静岡県", "しずおかけん", "シズオカケン", "Shizuoka"),
            ("23", "愛知県", "あいちけん", "アイチケン", "Aichi"),
            ("24", "三重県", "みえけん", "ミエケン", "Mie"),
            ("25", "滋賀県", "しがけん", "シガケン", "Shiga"),
            ("26", "京都府", "きょうとふ", "キョウトフ", "Kyoto"),
            ("27", "大阪府", "おおさかふ", "オオサカフ", "Osaka"),
            ("28", "兵庫県", "ひょうごけん", "ヒョウゴケン", "Hyogo"),
            ("29", "奈良県", "ならけん", "ナラケン", "Nara"),
            ("30", "和歌山県", "わかやまけん", "ワカヤマケン", "Wakayama"),
            ("31", "鳥取県", "とっとりけん", "トットリケン", "Tottori"),
            ("32", "島根県", "しまねけん", "シマネケン", "Shimane"),
            ("33", "岡山県", "おかやまけん", "オカヤマケン", "Okayama"),
            ("34", "広島県", "ひろしまけん", "ヒロシマケン", "Hiroshima"),
            ("35", "山口県", "やまぐちけん", "ヤマグチケン", "Yamaguchi"),
            ("36", "徳島県", "とくしまけん", "トクシマケン", "Tokushima"),
            ("37", "香川県", "かがわけん", "カガワケン", "Kagawa"),
            ("38", "愛媛県", "えひめけん", "エヒメケン", "Ehime"),
            ("39", "高知県", "こうちけん", "コウチケン", "Kochi"),
            ("40", "福岡県", "ふくおかけん", "フクオカケン", "Fukuoka"),
            ("41", "佐賀県", "さがけん", "サガケン", "Saga"),
            ("42", "長崎県", "ながさきけん", "ナガサキケン", "Nagasaki"),
            ("43", "熊本県", "くまもとけん", "クマモトケン", "Kumamoto"),
            ("44", "大分県", "おおいたけん", "オオイタケン", "Oita"),
            ("45", "宮崎県", "みやざきけん", "ミヤザキケン", "Miyazaki"),
            ("46", "鹿児島県", "かごしまけん", "カゴシマケン", "Kagoshima"),
            ("47", "沖縄県", "おきなわけん", "オキナワケン", "Okinawa"),
        ]
        
        for code, kanji, hiragana, katakana, romaji in prefecture_data:
            prefecture = Prefecture(
                code=code,
                name_kanji=kanji,
                name_hiragana=hiragana,
                name_katakana=katakana,
                name_romaji=romaji
            )
            db.add(prefecture)
            
        db.commit()
        print(f"Loaded {len(prefecture_data)} prefectures")
        
    def load_postal_code_data(self, db: Session):
        """Load postal code data from CSV"""
        print("Loading postal code data...")
        
        csv_path = os.path.join(self.data_dir, "KEN_ALL.CSV")
        if not os.path.exists(csv_path):
            print("Postal code CSV not found, downloading...")
            self.download_postal_code_data()
            
        # Get prefecture mapping
        prefectures = {p.name_kanji: p for p in db.query(Prefecture).all()}
        
        count = 0
        with open(csv_path, 'r', encoding='shift_jis') as file:
            reader = csv.reader(file)
            for row in reader:
                if len(row) >= 15:  # Ensure we have enough columns
                    postal_code = row[2]  # 7-digit postal code
                    prefecture_name = row[6]  # Prefecture name in kanji
                    city_name = row[7]  # City name in kanji
                    town_area = row[8]  # Town/area name in kanji
                    town_area_kana = row[5]  # Town/area name in katakana
                    
                    if prefecture_name in prefectures:
                        prefecture = prefectures[prefecture_name]
                        
                        # Create or get city
                        city = db.query(City).filter_by(
                            name_kanji=city_name,
                            prefecture_id=prefecture.id
                        ).first()
                        
                        if not city:
                            city = City(
                                prefecture_id=prefecture.id,
                                name_kanji=city_name,
                                name_hiragana=jaconv.kata2hira(row[4]),  # City name kana to hiragana
                                name_katakana=row[4],  # City name in katakana
                                name_romaji=jaconv.kata2alphabet(row[4])  # Rough romaji conversion
                            )
                            db.add(city)
                            db.flush()  # Get the ID
                            
                        # Add postal code
                        postal_code_obj = PostalCode(
                            code=postal_code,
                            prefecture_id=prefecture.id,
                            city_id=city.id,
                            town_area_kanji=town_area,
                            town_area_katakana=town_area_kana,
                            town_area_hiragana=jaconv.kata2hira(town_area_kana),
                            is_partial=False
                        )
                        db.add(postal_code_obj)
                        
                        count += 1
                        if count % 1000 == 0:
                            db.commit()
                            print(f"Processed {count} postal codes...")
                            
        db.commit()
        print(f"Loaded {count} postal codes")
        
    def load_normalization_rules(self, db: Session):
        """Load common Japanese address normalization rules"""
        print("Loading normalization rules...")
        
        rules = [
            # Number formatting
            ("number_format", "１", "1", 10),
            ("number_format", "２", "2", 10),
            ("number_format", "３", "3", 10),
            ("number_format", "４", "4", 10),
            ("number_format", "５", "5", 10),
            ("number_format", "６", "6", 10),
            ("number_format", "７", "7", 10),
            ("number_format", "８", "8", 10),
            ("number_format", "９", "9", 10),
            ("number_format", "０", "0", 10),
            
            # Common abbreviations
            ("abbreviation", "都", "都", 5),
            ("abbreviation", "府", "府", 5),
            ("abbreviation", "県", "県", 5),
            ("abbreviation", "市", "市", 5),
            ("abbreviation", "区", "区", 5),
            ("abbreviation", "町", "町", 5),
            ("abbreviation", "村", "村", 5),
            
            # Address formatting
            ("format", "　", " ", 8),  # Full-width space to half-width
            ("format", "丁目", "丁目", 3),
            ("format", "番地", "番地", 3),
            ("format", "号", "号", 3),
            
            # NEW: Specific address format normalization rules
            ("address_format", "(\\d+)丁目(\\d+)番地", "\\1-\\2", 6),  # 1丁目2番地 -> 1-2
            
            # NEW: Suffix removal rules
            ("suffix_removal", "(\\d+[-－]\\d+[-－]\\d+)\\s*(他|等|など|その他|付近|一帯)\\b", "\\1", 5),
            ("suffix_removal", "(\\d+[-－]\\d+)\\s*(他|等|など|その他|付近|一帯)\\b", "\\1", 5),
            ("suffix_removal", "(\\d+)\\s*(他|等|など|その他|付近|一帯)\\b", "\\1", 5),
            
            # NEW: Comma handling rules
            ("comma_handling", "^([^,，]+)[,，].*$", "\\1", 4),  # Keep only part before comma
            
            # Common kanji variants
            ("kanji_variant", "龍", "竜", 7),
            ("kanji_variant", "邊", "辺", 7),
            ("kanji_variant", "澤", "沢", 7),
            ("kanji_variant", "齋", "斎", 7),
        ]
        
        for rule_type, pattern, replacement, priority in rules:
            rule = NormalizationRule(
                rule_type=rule_type,
                pattern=pattern,
                replacement=replacement,
                priority=priority,
                is_active=True
            )
            db.add(rule)
            
        db.commit()
        print(f"Loaded {len(rules)} normalization rules")

def initialize_data():
    """Initialize all data"""
    print("Creating database tables...")
    create_tables()
    
    loader = JapaneseAddressDataLoader()
    db = SessionLocal()
    
    try:
        # Check if data already exists
        if db.query(Prefecture).count() > 0:
            print("Data already exists, skipping initialization")
            return
            
        loader.load_prefecture_data(db)
        loader.download_postal_code_data()
        loader.load_postal_code_data(db)
        loader.load_normalization_rules(db)
        
        print("Data initialization completed!")
        
    except Exception as e:
        print(f"Error during data initialization: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    initialize_data()
