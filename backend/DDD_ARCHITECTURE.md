# Domain-Driven Design Architecture

This document describes the Domain-Driven Design (DDD) architecture implementation for the Japanese Address Normalization application.

## 🏗️ Architecture Overview

The application follows a layered DDD architecture with clear separation of concerns:

```
┌─────────────────────────────────────┐
│        Presentation Layer          │  ← Controllers, API Models
├─────────────────────────────────────┤
│        Application Layer            │  ← DTOs, Application Services
├─────────────────────────────────────┤
│           Domain Layer              │  ← Entities, Value Objects, Services
├─────────────────────────────────────┤
│       Infrastructure Layer          │  ← Repositories, Database, External APIs
└─────────────────────────────────────┘
```

## 📁 Directory Structure

```
backend/
├── domain/                     # Domain Layer (Pure Business Logic)
│   ├── models/                 # Entities and Aggregates
│   │   ├── prefecture.py       # Prefecture Entity
│   │   ├── city.py             # City Entity
│   │   ├── address_components.py # Address Components Value Object
│   │   └── address_aggregate.py  # Address Aggregate Root
│   ├── value_objects/          # Value Objects
│   │   ├── address.py          # Address-related VOs
│   │   ├── geography.py        # Geographic VOs
│   │   └── normalization.py   # Normalization VOs
│   ├── services/               # Domain Services
│   │   └── address_normalization_service.py
│   └── repositories/           # Repository Interfaces
│       ├── prefecture_repository.py
│       └── city_repository.py
├── application/                # Application Layer (Use Cases)
│   ├── services/               # Application Services
│   │   └── address_normalization_application_service.py
│   └── dto/                    # Data Transfer Objects
│       ├── address_normalization_request.py
│       ├── address_normalization_response.py
│       ├── address_components_dto.py
│       └── address_suggestion_dto.py
├── infrastructure/             # Infrastructure Layer (External Concerns)
│   ├── database/               # Database Configuration
│   └── repositories/           # Repository Implementations
├── presentation/               # Presentation Layer (API Interface)
│   └── controllers/
│       └── address_controller.py
└── main.py                     # Application Entry Point
```

## 🎯 Domain Layer

### Value Objects

**Purpose**: Immutable objects that represent domain concepts with built-in validation.

#### Address Value Objects (`domain/value_objects/address.py`)
- `PostalCode`: Japanese 7-digit postal code with validation
- `PrefectureName`: Prefecture name with abbreviation handling
- `CityName`: City/ward/town/village name validation
- `BuildingNumber`: Building number normalization
- `RawAddress`: Original address input
- `NormalizedAddress`: Processed address output

#### Geography Value Objects (`domain/value_objects/geography.py`)
- `PrefectureCode`: JIS X 0401 prefecture codes (01-47)
- `Coordinates`: Geographic coordinates with validation
- `GeographicRegion`: Japanese geographic regions enum

#### Normalization Value Objects (`domain/value_objects/normalization.py`)
- `ConfidenceScore`: Normalization confidence (0-100)
- `NormalizationRuleType`: Types of normalization rules
- `RulePriority`: Rule priority levels

### Entities

**Purpose**: Objects with identity that can change over time.

#### Prefecture Entity (`domain/models/prefecture.py`)
```python
@dataclass
class Prefecture:
    id: int
    code: PrefectureCode
    name_kanji: PrefectureName
    name_hiragana: str
    name_katakana: str
    name_romaji: str
    
    def matches_name(self, name: str) -> bool:
        # Business logic for name matching
    
    def get_region(self) -> GeographicRegion:
        # Get geographic region
```

#### City Entity (`domain/models/city.py`)
```python
@dataclass
class City:
    id: int
    prefecture_id: int
    name_kanji: CityName
    
    def is_ward(self) -> bool:
        # Check if this is a ward (区)
    
    def get_type(self) -> str:
        # Get administrative division type
```

### Domain Services

**Purpose**: Business logic that doesn't naturally belong to a single entity or value object.

#### Address Normalization Service (`domain/services/address_normalization_service.py`)
```python
class AddressNormalizationService:
    def normalize_address(self, raw_address: RawAddress) -> Tuple[NormalizedAddress, List[NormalizationRuleType]]:
        # Core normalization logic
        
    def extract_components(self, normalized_address: NormalizedAddress) -> AddressComponents:
        # Extract address components
        
    def calculate_confidence_score(self, components: AddressComponents) -> ConfidenceScore:
        # Calculate normalization confidence
```

### Repository Interfaces

**Purpose**: Define contracts for data access without implementation details.

```python
class PrefectureRepository(ABC):
    @abstractmethod
    async def get_by_code(self, code: PrefectureCode) -> Optional[Prefecture]:
        pass
```

## 🔧 Application Layer

### Application Services

**Purpose**: Orchestrate domain services and manage use cases.

#### Address Normalization Application Service
```python
class AddressNormalizationApplicationService:
    async def normalize_address(self, request: AddressNormalizationRequest) -> AddressNormalizationResponse:
        # 1. Convert DTO to domain objects
        # 2. Call domain services
        # 3. Convert results to DTOs
        # 4. Handle cross-cutting concerns (logging, timing)
```

### DTOs (Data Transfer Objects)

**Purpose**: Transfer data between layers without exposing domain model structure.

- `AddressNormalizationRequest`: Input from presentation layer
- `AddressNormalizationResponse`: Output to presentation layer
- `AddressComponentsDTO`: Parsed address components
- `AddressSuggestionDTO`: Address suggestions

## 🌐 Presentation Layer

### Controllers

**Purpose**: Handle HTTP requests and responses, convert between API models and DTOs.

```python
@router.post("/normalize")
async def normalize_address(
    request: AddressNormalizationAPIRequest,
    service: AddressNormalizationApplicationService = Depends(get_address_normalization_service)
) -> AddressNormalizationAPIResponse:
    # 1. Validate API request
    # 2. Convert to application DTO
    # 3. Call application service
    # 4. Convert response to API model
```

## 🔄 Data Flow

```mermaid
graph TD
    A[HTTP Request] --> B[Controller]
    B --> C[API Model Validation]
    C --> D[Convert to DTO]
    D --> E[Application Service]
    E --> F[Convert to Domain Objects]
    F --> G[Domain Service]
    G --> H[Business Logic]
    H --> I[Convert to DTO]
    I --> J[Convert to API Model]
    J --> K[HTTP Response]
```

## 🎨 Design Patterns Used

### 1. **Repository Pattern**
- Abstracts data access behind interfaces
- Enables testing with mock implementations
- Separates domain logic from infrastructure concerns

### 2. **Factory Pattern**
- Value object creation with validation
- DTO creation with defaults

### 3. **Strategy Pattern**
- Different normalization strategies for different rule types
- Pluggable suggestion algorithms

### 4. **Dependency Injection**
- Loose coupling between layers
- Easy testing and configuration

## 🧪 Testing Strategy

### Unit Tests
- **Value Objects**: Test validation logic and behavior
- **Entities**: Test business logic methods
- **Domain Services**: Test core business logic
- **Application Services**: Test orchestration logic

### Integration Tests
- **Repository Implementations**: Test data access
- **API Endpoints**: Test end-to-end functionality

### Example Test Structure
```python
class TestPostalCode:
    def test_valid_postal_code_creation(self):
        postal_code = PostalCode.from_string("1500013")
        assert postal_code is not None
        assert postal_code.formatted() == "150-0013"
    
    def test_invalid_postal_code_returns_none(self):
        postal_code = PostalCode.from_string("invalid")
        assert postal_code is None
```

## 🔧 Type Safety

### Comprehensive Type Definitions
- All value objects have strict validation
- Pydantic models for API layer
- Type hints throughout the codebase
- Enum types for constants

### Example Value Object with Types
```python
@dataclass(frozen=True)
class PostalCode(AddressValueObject):
    value: str
    
    def __post_init__(self):
        if not self.is_valid():
            raise ValueError(f"Invalid postal code: {self.value}")
    
    def is_valid(self) -> bool:
        clean_value = self.value.replace("-", "")
        return bool(re.match(r"^\d{7}$", clean_value))
```

## 🚀 Benefits of This Architecture

### 1. **Separation of Concerns**
- Each layer has a single responsibility
- Business logic is isolated in the domain layer
- Infrastructure concerns are separated

### 2. **Testability**
- Domain logic can be tested without infrastructure
- Repository interfaces enable mocking
- Clear boundaries make testing easier

### 3. **Maintainability**
- Changes to business logic only affect domain layer
- API changes only affect presentation layer
- Clear structure makes code easier to understand

### 4. **Type Safety**
- Comprehensive type definitions prevent runtime errors
- Value objects ensure data validity
- Strong typing aids IDE support and refactoring

### 5. **Extensibility**
- New normalization rules can be added easily
- New endpoints can be added without affecting core logic
- Repository pattern allows switching data sources

## 📝 Usage Examples

### Creating Value Objects
```python
# Safe creation with validation
postal_code = PostalCode.from_string("150-0013")
prefecture = PrefectureName.from_string("東京都")
confidence = ConfidenceScore.from_int(85)
```

### Using Domain Services
```python
service = AddressNormalizationService()
raw_address = RawAddress.from_string("東京都渋谷区恵比寿１－１－１")
normalized, rules = service.normalize_address(raw_address)
components = service.extract_components(normalized)
confidence = service.calculate_confidence_score(components)
```

### Application Service Usage
```python
app_service = AddressNormalizationApplicationService(domain_service)
request = AddressNormalizationRequest.create("東京都渋谷区恵比寿１－１－１")
response = await app_service.normalize_address(request)
```

This DDD architecture provides a solid foundation for the Japanese address normalization system with clear separation of concerns, strong typing, and comprehensive business logic encapsulation.
