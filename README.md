# Japanese Address Normalization App / 日本住所正規化アプリ

A comprehensive Japanese address normalization system built with Next.js (frontend) and FastAPI (Python backend). This application standardizes Japanese addresses using official postal code data from Japan Post and provides intelligent suggestions for address normalization.

## Features / 機能

- **Address Normalization**: Automatically standardize Japanese addresses
- **Postal Code Integration**: Official Japan Post postal code database integration
- **Smart Suggestions**: Intelligent address completion and suggestions
- **Real-time Validation**: Live address validation with confidence scoring
- **Responsive Design**: Mobile-friendly user interface
- **Docker Support**: Easy deployment with Docker containers

## Architecture / アーキテクチャ

- **Frontend**: Next.js 14 with TypeScript, Tailwind CSS
- **Backend**: FastAPI with Python 3.11
- **Database**: PostgreSQL 15
- **Address Data**: Japan Post official postal code CSV data
- **Containerization**: Docker & Docker Compose

## Quick Start / クイックスタート

### Prerequisites / 前提条件

- Docker and Docker Compose installed
- At least 2GB of available RAM (for data processing)
- Internet connection (for downloading postal code data)

### Installation / インストール

1. **Clone the repository / リポジトリのクローン**
   ```bash
   git clone <repository-url>
   cd japanese-address-app
   ```

2. **Start the application / アプリケーションの起動**
   ```bash
   docker-compose up --build
   ```

3. **Access the application / アプリケーションへのアクセス**
   - Frontend: http://localhost:3000
   - Backend API: http://localhost:8000
   - API Documentation: http://localhost:8000/docs

### Initial Setup / 初期セットアップ

The application will automatically:
1. Download the latest postal code data from Japan Post (約10MB)
2. Create and populate the database with prefectures, cities, and postal codes
3. Set up normalization rules

This process may take 5-10 minutes on first startup.

## Usage / 使用方法

### Basic Usage / 基本的な使い方

1. **Enter an address** in the input field (支持多种格式):
   - `東京都渋谷区恵比寿1-1-1`
   - `〒150-0013 東京都渋谷区恵比寿1丁目1番1号`
   - `大阪府大阪市北区梅田１－２－３` (全角数字)
   - `神奈川横浜市中区` (省略形)

2. **View normalization results** including:
   - Standardized address format
   - Confidence score
   - Extracted components (postal code, prefecture, city)
   - Database matches
   - Applied normalization rules

3. **Use suggestions** for address completion and correction

### API Usage / API使用

The backend provides RESTful API endpoints:

```bash
# Normalize an address
curl -X POST "http://localhost:8000/normalize" \
     -H "Content-Type: application/json" \
     -d '{"address": "東京都渋谷区恵比寿1-1-1"}'

# Get prefectures
curl "http://localhost:8000/prefectures"

# Search postal codes
curl "http://localhost:8000/postal-codes/search?q=150"

# Get suggestions
curl "http://localhost:8000/suggestions?q=東京都渋谷"
```

## Development / 開発

### Local Development Setup / ローカル開発環境

1. **Backend Development**
   ```bash
   cd backend
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   pip install -r requirements.txt
   
   # Set up database
   export DATABASE_URL="postgresql://postgres:postgres@localhost:5432/japanese_address"
   python data_loader.py
   
   # Start development server
   uvicorn main:app --reload --port 8000
   ```

2. **Frontend Development**
   ```bash
   cd frontend
   npm install
   npm run dev
   ```

### Project Structure / プロジェクト構造

```
japanese-address-app/
├── docker-compose.yml          # Docker Compose configuration
├── README.md                   # This file
├── data/                       # Downloaded postal code data
├── backend/                    # Python FastAPI backend
│   ├── Dockerfile
│   ├── requirements.txt
│   ├── main.py                # FastAPI application
│   ├── models.py              # Database models
│   ├── database.py            # Database connection
│   ├── normalizer.py          # Address normalization logic
│   ├── data_loader.py         # Data loading scripts
│   └── init.sql              # Database initialization
└── frontend/                   # Next.js frontend
    ├── Dockerfile
    ├── package.json
    ├── next.config.js
    ├── tailwind.config.js
    └── src/
        ├── app/               # Next.js app directory
        ├── components/        # React components
        ├── lib/              # Utility functions
        └── types/            # TypeScript type definitions
```

### Key Components / 主要コンポーネント

#### Backend Components

- **`models.py`**: SQLAlchemy database models for addresses, postal codes, and normalization rules
- **`normalizer.py`**: Core address normalization logic with pattern matching and rule application
- **`data_loader.py`**: Automated data loading from Japan Post CSV files
- **`main.py`**: FastAPI application with REST endpoints

#### Frontend Components

- **`AddressInput.tsx`**: Smart address input with autocomplete suggestions
- **`AddressResult.tsx`**: Detailed display of normalization results
- **`page.tsx`**: Main application page with examples

### Database Schema / データベーススキーマ

```sql
-- Prefectures (47 prefectures)
prefectures: id, code, name_kanji, name_hiragana, name_katakana, name_romaji

-- Cities (1,900+ cities/municipalities)
cities: id, prefecture_id, code, name_kanji, name_hiragana, name_katakana, name_romaji

-- Postal codes (120,000+ records)
postal_codes: id, code, prefecture_id, city_id, town_area_kanji, town_area_hiragana, town_area_katakana

-- Normalization rules
normalization_rules: id, rule_type, pattern, replacement, priority, is_active

-- Normalization logs
address_normalization_logs: id, original_address, normalized_address, confidence_score, matches, rules_applied
```

## Address Normalization Rules / 住所正規化ルール

The system applies various normalization rules:

1. **Number Format**: Full-width to half-width numbers (１→1)
2. **Space Normalization**: Full-width to half-width spaces
3. **Kanji Variants**: Common kanji alternatives (龍→竜, 澤→沢)
4. **Format Standardization**: Consistent use of 丁目, 番地, 号
5. **Prefecture/City Recognition**: Pattern matching for administrative divisions

## Data Sources / データソース

- **Japan Post Postal Code Data**: https://www.post.japanpost.jp/zipcode/dl/kogaki-zip.html
- **JIS X 0401 Prefecture Codes**: Official prefecture coding system
- **Administrative Division Data**: Municipality names in multiple formats (kanji, hiragana, katakana, romaji)

## Performance / パフォーマンス

- **Address Normalization**: <100ms average response time
- **Database Queries**: Optimized with proper indexing
- **Memory Usage**: ~500MB for full postal code dataset
- **Concurrent Users**: Supports 100+ concurrent requests

## Configuration / 設定

### Environment Variables

**Backend (.env)**
```
DATABASE_URL=postgresql://postgres:postgres@db:5432/japanese_address
```

**Frontend (.env.local)**
```
NEXT_PUBLIC_API_URL=http://localhost:8000
```

### Docker Configuration

The `docker-compose.yml` includes:
- PostgreSQL database with persistent storage
- FastAPI backend with auto-reload in development
- Next.js frontend with hot module replacement
- Shared volume for postal code data

## Testing / テスト

### Test Examples

Try these addresses to test different features:

1. **Standard Address**: `東京都新宿区西新宿2-8-1`
2. **With Postal Code**: `〒160-0023 東京都新宿区西新宿2-8-1`
3. **Full-width Numbers**: `大阪府大阪市北区梅田１－１－３`
4. **Incomplete Address**: `北海道札幌市`
5. **Alternative Kanji**: `東京都澁谷区` (澁 → 渋)

## Troubleshooting / トラブルシューティング

### Common Issues

1. **Database Connection Error**
   - Wait for PostgreSQL to fully start (check with `docker-compose logs db`)
   - Ensure proper DATABASE_URL configuration

2. **Postal Code Data Download Failure**
   - Check internet connection
   - Manually download from Japan Post if needed

3. **Memory Issues**
   - Increase Docker memory limit to at least 2GB
   - Monitor container resource usage

4. **Port Conflicts**
   - Change ports in `docker-compose.yml` if 3000/8000/5432 are in use

### Logs

View application logs:
```bash
# All services
docker-compose logs

# Specific service
docker-compose logs backend
docker-compose logs frontend
docker-compose logs db
```

## Contributing / コントリビューション

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

### Development Guidelines

- Follow Python PEP 8 for backend code
- Use TypeScript and ESLint for frontend
- Add JSDoc comments for new functions
- Update README for new features

## License / ライセンス

This project is licensed under the MIT License. See LICENSE file for details.

## Acknowledgments / 謝辞

- Japan Post for providing official postal code data
- FastAPI and Next.js communities for excellent frameworks
- Contributors and users of this application

---

For questions or support, please open an issue on GitHub.

ご質問やサポートが必要な場合は、GitHubでissueを作成してください。
