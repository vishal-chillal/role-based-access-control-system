# Architecture Documentation - Office Access Control System (v1)

## 🏗 High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                         Client (Door Reader)                     │
│                                                                   │
│    RFID Card → Door Reader → HTTP POST /api/v1/access/check    │
└────────────────────────────┬────────────────────────────────────┘
                             │
                    ┌────────▼────────┐
                    │   FastAPI App   │
                    │    (Routers)    │
                    └────────┬────────┘
                             │
        ┌────────────────────┼────────────────────┐
        │                    │                    │
    ┌───▼──┐           ┌────▼─────┐         ┌────▼──┐
    │Users │           │  Roles   │         │ Doors │
    └───┬──┘           └────┬─────┘         └────┬──┘
        │                   │                    │
        └───────┬───────────┼───────────────────┘
                │           │
          ┌─────▼───────┐   │
          │   User +    │   │
          │   Role_ID   │   │
          └─────────────┘   │
                            │
                    ┌───────▼──────────┐
                    │ RoleDoorAccess   │ (Core RBAC)
                    │ (role_id →       │
                    │  door_id)        │
                    └──────────────────┘
                            ▲
                            │
                    ┌───────┴──────────┐
                    │  Access Control  │
                    │     Service      │
                    │ (check_access)   │
                    └──────────────────┘
                            ▲
                            │
                    ┌───────┴──────────┐
                    │   Database       │
                    │  (PostgreSQL)    │
                    └──────────────────┘
```

---

## 🗄 Database Schema (v1 - Pure RBAC)

### Entities

#### 1. **Users Table**
```sql
users:
  - id (PK)
  - name (VARCHAR 100)
  - email (VARCHAR 100, UNIQUE)
  - role_id (FK → roles.id)
  - status (ENUM: active, inactive, terminated)
  - created_at (TIMESTAMP)
  - updated_at (TIMESTAMP)
```

**Purpose:** Store information about all personnel in the system.

**Status Workflow:**
- `active` → User can access doors (if role permits)
- `inactive` → User cannot access (e.g., on leave)
- `terminated` → User permanently denied (e.g., left company)

---

#### 2. **Roles Table**
```sql
roles:
  - id (PK)
  - name (VARCHAR 50, UNIQUE)
  - description (TEXT)
  - created_at (TIMESTAMP)
  - updated_at (TIMESTAMP)
```

**Purpose:** Define logical groupings of permissions.

**Examples:**
- HR: Leads, HR room access
- Finance: Finance room, server room
- Intern: Common areas, coffee room
- Admin: All areas (assigned via RoleDoorAccess)

---

#### 3. **Doors Table**
```sql
doors:
  - id (PK)
  - name (VARCHAR 100)
  - floor (INT)
  - is_restricted (BOOLEAN)
  - created_at (TIMESTAMP)
  - updated_at (TIMESTAMP)
```

**Purpose:** Represent physical access points.

**Examples:**
- Main Gate (Floor 1)
- Server Room (Floor 2, restricted)
- Coffee Room (Floor 1)

---

#### 4. **RoleDoorAccess Table** ⭐ (Core RBAC)
```sql
role_door_access:
  - id (PK)
  - role_id (FK → roles.id)
  - door_id (FK → doors.id)
  - created_at (TIMESTAMP)
  - updated_at (TIMESTAMP)
  - UNIQUE(role_id, door_id)
```

**Purpose:** Core RBAC mapping - defines which roles can access which doors.

**Example Entries:**
| role_id | door_id |
|---------|---------|
| 1 (HR)  | 1 (Main Gate) |
| 1 (HR)  | 5 (HR Room)   |
| 2 (Finance) | 8 (Finance Room) |
| 2 (Finance) | 9 (Server Room)  |

---

#### 5. **AccessCards Table**
```sql
access_cards:
  - id (PK)
  - card_uid (VARCHAR 100, UNIQUE)  # RFID UID
  - user_id (FK → users.id)
  - is_active (BOOLEAN)
  - created_at (TIMESTAMP)
  - updated_at (TIMESTAMP)
```

**Purpose:** Store physical access cards assigned to users.

**Workflow:**
- When card is scanned → `card_uid` is read
- System looks up user via `user_id`
- User's role is used for access check
- Each user can have multiple cards

---

## 🔄 Access Check Flow (v1)

```
Door Reader Scan
      ↓
  card_uid captured (RFID: "RFID123456")
      ↓
  POST /api/v1/access/check
  {
    "card_uid": "RFID123456",
    "door_id": 5
  }
      ↓
  ┌─ Step 1: Find Access Card
  │  SELECT * FROM access_cards WHERE card_uid = "RFID123456" AND is_active = TRUE
  │  ✗ Not found? → Return: INVALID_OR_INACTIVE_CARD (401)
  │  ✓ Found? → Get user_id = 42
      ↓
  ┌─ Step 2: Validate User Status
  │  SELECT * FROM users WHERE id = 42
  │  ✗ User null? → Return: INVALID_OR_INACTIVE_CARD (401)
  │  ✗ User status ≠ 'active'? → Return: INACTIVE_USER (403)
  │  ✓ User is active? → Get role_id = 1 (HR)
      ↓
  ┌─ Step 3: Check RBAC Mapping
  │  SELECT * FROM role_door_access 
  │  WHERE role_id = 1 AND door_id = 5
  │  ✗ Not found? → Return: ROLE_HAS_NO_ACCESS (403)
  │  ✓ Found? → Return: ACCESS_GRANTED (200)
      ↓
  Door Opens! 🚪
```

---

## 📊 Access Check Decision Tree

```
Is card active?
├─ NO  → 401 UNAUTHORIZED (INVALID_OR_INACTIVE_CARD)
└─ YES → Does user exist?
    ├─ NO  → 401 UNAUTHORIZED (INVALID_OR_INACTIVE_CARD)
    └─ YES → Is user status = 'active'?
        ├─ NO  → 403 FORBIDDEN (INACTIVE_USER)
        └─ YES → Does role have door access?
            ├─ NO  → 403 FORBIDDEN (ROLE_HAS_NO_ACCESS)
            └─ YES → 200 OK (ACCESS_GRANTED) ✅
```

---

## 🏛 API Layer Architecture

### Routers (Endpoints)

Each router handles a specific resource:

```
api/routers/
├── users.py              # User CRUD
├── roles.py              # Role CRUD
├── doors.py              # Door CRUD
├── role_doors.py         # Role-Door mapping CRUD
├── access_cards.py       # Access card CRUD
└── access.py             # ⭐ Access check endpoint
```

### Service Layer

Business logic is isolated in services:

```
services/
├── user_service.py           # User operations
├── role_service.py           # Role operations
├── door_service.py           # Door operations
├── role_door_service.py      # RBAC mapping operations
├── access_card_service.py    # Access card operations
└── access_control_service.py # ⭐ Access verification logic
```

### Schema Layer (Pydantic)

Request/response validation:

```
schemas/
├── user.py           # UserCreate, UserResponse, UserUpdateStatus
├── role.py           # RoleCreate, RoleResponse
├── door.py           # DoorCreate, DoorResponse
├── access_card.py    # AccessCardCreate, AccessCardResponse
└── access.py         # AccessCheckRequest, AccessCheckResponse
```

---

## 🔄 Request Lifecycle Example: Creating User

```
HTTP POST /api/v1/users
{
  "name": "John Doe",
  "email": "john@example.com",
  "role_id": 1,
  "status": "active"
}
      ↓
Router (users.py)
  └─ receive request
  └─ validate with UserCreate schema
  └─ call UserService.create_user()
      ↓
Service (user_service.py)
  └─ check if user already exists
  └─ validate role_id exists
  └─ validate status is valid
  └─ create User object
  └─ save to database
  └─ return User or error string
      ↓
Router (users.py)
  └─ check if result is error string
  └─ if error: raise HTTPException with mapped status code
  └─ if success: return UserResponse
      ↓
HTTP Response 201 Created
{
  "id": 1,
  "name": "John Doe",
  "email": "john@example.com",
  "role_id": 1,
  "status": "active"
}
```

---

## 🛡 Error Handling Pattern

The system uses a **consistent error mapping** pattern:

### Constants
```python
class UserManagementReason:
    USER_ALREADY_EXISTS = "USER_ALREADY_EXISTS"
    USER_NOT_FOUND = "USER_NOT_FOUND"
    INVALID_STATUS = "INVALID_STATUS"
```

### Services
Return either:
- Success: `User | bool | list` (actual object)
- Failure: `str` (reason constant)

```python
def create_user(...) -> User | str:
    if existing_user:
        return UserManagementReason.USER_ALREADY_EXISTS
    return new_user  # Success
```

### HTTP Status Mapper
```python
USER_REASON_TO_HTTP_STATUS = {
    UserManagementReason.USER_ALREADY_EXISTS: 409,  # CONFLICT
    UserManagementReason.USER_NOT_FOUND: 404,
    UserManagementReason.INVALID_STATUS: 400,
}
```

### Routers
```python
@router.post("/users")
def create_user(payload: UserCreate, db: Session) -> UserResponse:
    user = UserService.create_user(...)
    if isinstance(user, str):
        status_code = USER_REASON_TO_HTTP_STATUS.get(user)
        raise HTTPException(status_code=status_code, detail={"reason": user})
    return user
```

---

## 🔑 Key Design Principles

### 1. **Separation of Concerns**
- **Routers:** Handle HTTP concerns only
- **Services:** Contain all business logic
- **Models:** Define data structure
- **Schemas:** Validate input/output

### 2. **Single Responsibility**
- Each service class has ONE reason to change
- Each function does ONE thing well

### 3. **Consistency**
- All services follow same error handling pattern
- All docstrings follow same format
- All endpoints return consistent response structure

### 4. **Scalability**
- Versioned API endpoints (`/api/v1/`)
- Service layer allows business logic reuse
- Easy to add v2 features without breaking v1

### 5. **Testability**
- Services are unit-testable (no FastAPI dependencies)
- Routers tested via HTTP client (integration tests)
- Use factories for test data creation

---

## 📈 Evolution Path (v1 → v2 → v3 → v4)

### v1: Pure RBAC (Current)
```
User → Role → Door ✓
Static permission assignment
```

### v2: Groups + User Groups
```
User → [User Groups] → Role → Door
User → [Ad-hoc Access] → Door
```

### v3: Attributes (ABAC)
```
User → [Attributes: dept, level, floor]
       → Policy Engine
       → Decision: Allow/Deny
```

### v4: Time-based + Conditions
```
User → [Conditions: time, location, device]
      → Policy Engine
      → Dynamic decision
```

---

## 🚀 Deployment Considerations

### Current (v1)
- Single machine deployment
- PostgreSQL database required
- Environment variables for config
- No external dependencies beyond Python packages

### For Production v2+
- Docker containerization
- Kubernetes orchestration
- Read replicas for database
- Redis caching for access checks
- API rate limiting
- Audit logging
- JWT authentication middleware

---

## 📚 Related Files

- **[v1-api-endpoints.md](v1-api-endpoints.md)** - Detailed endpoint specs
- **[v1-db-schema.md](v1-db-schema.md)** - Database schema SQL
- **[README.md](../README.md)** - Project overview

---

**Last Updated:** January 2026
**Version:** 1.0
