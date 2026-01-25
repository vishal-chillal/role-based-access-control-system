# 🔐 Office Access Control System (RBAC)

[![pipeline status](https://gitlab.com/vishal-k3gster/role-based-access-control-system/badges/main/pipeline.svg)](https://gitlab.com/vishal-k3gster/role-based-access-control-system/-/commits/main)
[![coverage report](https://gitlab.com/vishal-k3gster/role-based-access-control-system/badges/main/coverage.svg)](https://gitlab.com/vishal-k3gster/role-based-access-control-system/-/commits/main)
![Python Version](https://img.shields.io/badge/python-3.13-blue.svg)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115+-009485.svg?logo=fastapi&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-336791.svg?logo=postgresql&logoColor=white)
![Code Style](https://img.shields.io/badge/code%20style-black-000000.svg)
![Linter](https://img.shields.io/badge/linter-ruff-d7ff64.svg)
![License](https://img.shields.io/badge/license-MIT-green.svg)

> A production-grade REST API for managing physical access control using role-based access control (RBAC). Built with FastAPI, PostgreSQL, and SQLAlchemy.

## 📌 Problem Statement

Design and implement a REST API-based system to manage physical access control in an office using access cards and door readers.

The system allows administrators to:
- Create users and assign access cards
- Define doors across multiple floors  
- Assign roles and control access permissions
- Grant or revoke access dynamically
- Check access in real-time before opening doors

## ✅ Version 1 Status

**Status**: Complete and production-ready  
**API Version**: v1 - Pure RBAC  
**Test Coverage**: Comprehensive unit and integration tests

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) for v1 system design.

---

## 🏢 Office Access Model

**Users** → **Roles** → **Doors**

- **Users**: With unique access cards and status (active/inactive/terminated)
- **Roles**: Define access permissions (admin, hr, employee, etc.)
- **Doors**: Across floors with restriction levels
- **Access Control**: Real-time check based on card, user status, and role permissions

---

## 🛠 Tech Stack

- **Framework**: FastAPI with Python 3.13
- **Database**: PostgreSQL with SQLAlchemy ORM
- **Migrations**: Alembic for database versioning
- **Testing**: pytest with assertpy assertions
- **Code Quality**: Type hints, docstrings, comprehensive documentation

---

## 🚀 Quick Start

### Prerequisites
```bash
python3 --version  # 3.13 recommended
pip install -r requirements.txt
```

### Setup & Run
```bash
# 1. Setup environment
./scripts/setup_env.sh

# 2. Initialize database
alembic upgrade head

# 3. Seed test data (optional)
python -m scripts.seed_data

# 4. Start server
uvicorn app.main:app --reload
```

### Run Tests
```bash

# Unit tests only
pytest tests/unit/ -v

# Integration tests only
pytest tests/integration/ -v

# With coverage
pytest tests/ --cov=app --cov-report=html
```

---

## 📖 Documentation

| Doc | Purpose |
|-----|---------|
| [CONTRIBUTING.md](CONTRIBUTING.md) | How to contribute to this project |
| [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) | v1 System design and components |
| [docs/TESTING_GUIDE.md](docs/TESTING_GUIDE.md) | Testing guide and best practices |
| [docs/v1-api-endpoints.md](docs/v1-api-endpoints.md) | Complete API reference |
| [docs/v1-db-schema.md](docs/v1-db-schema.md) | Database schema and relationships |

---

## 🧱 Design Evolution (Roadmap)

### v1 – Pure RBAC ✅ (Current)
- User → Role → Doors
- Role-based access control with status management

### v2 – RBAC + Groups (Planned)
- User Groups and Door Groups
- Flexible group-based access assignments

### v3 – RBAC + ABAC (Planned)
- Attribute-based access (department, floor, time-based)
- Dynamic policy evaluation

### v4 – Policy Engine (Planned)
- Centralized policy evaluation engine
- Advanced rule-based access control

---

## 📁 Project Structure

```
fast_rbac/
├── app/
│   ├── main.py              # FastAPI application entry point
│   ├── api/routers/         # API endpoint routes
│   ├── models/              # SQLAlchemy ORM models
│   ├── schemas/             # Pydantic validation schemas
│   ├── services/            # Business logic layer
│   ├── core/
│   │   ├── config.py        # Application configuration
│   │   ├── constants.py     # Enums and constants
│   │   └── logging.py       # Logging setup
│   └── db/
│       └── session.py       # Database session management
│
├── tests/
│   ├── factories/           # Test data generators
│   ├── unit/                # Service layer tests
│   └── integration/         # API endpoint tests
│
├── migrations/              # Database migration scripts
└── docs/                    # Documentation
```

---

## 🔑 Key Features

- ✅ REST API with FastAPI
- ✅ Role-based access control (RBAC)
- ✅ Real-time access checking
- ✅ User status management (active/inactive/terminated)
- ✅ Access card tracking
- ✅ Comprehensive error handling
- ✅ Production-ready test suite
- ✅ Database migrations with Alembic
- ✅ Clean architecture with service layer
- ✅ Type hints and comprehensive docstrings
- ✅ GitLab CI with enforced coverage (>90%)
- ✅ Alembic-safe migrations in CI
- ✅ Isolated unit & integration databases
- ✅ Deterministic test factories

---

## 📊 API Endpoints

### Roles
- `POST /api/v1/roles/` - Create role
- `GET /api/v1/roles/` - List roles
- `GET /api/v1/roles/{role_id}` - Get role details
- `DELETE /api/v1/roles/{role_id}` - Delete role

### Users
- `POST /api/v1/users/` - Create user
- `GET /api/v1/users/` - List users
- `GET /api/v1/users/{user_id}` - Get user details
- `PATCH /api/v1/users/{user_id}/status` - Update user status
- `DELETE /api/v1/users/{user_id}` - Terminate user

### Doors
- `POST /api/v1/doors/` - Create door
- `GET /api/v1/doors/` - List doors
- `GET /api/v1/doors/{door_id}` - Get door details
- `DELETE /api/v1/doors/{door_id}` - Delete door

### Access Cards
- `POST /api/v1/access-cards/` - Create access card
- `GET /api/v1/access-cards/` - List cards
- `GET /api/v1/access-cards/{card_id}` - Get card details
- `PATCH /api/v1/access-cards/{card_id}/state` - Update card state
- `DELETE /api/v1/access-cards/{card_id}` - Delete card

### Role-Door Mapping
- `POST /api/v1/roles/{role_id}/doors/{door_id}` - Grant role access to door
- `GET /api/v1/roles/{role_id}/doors` - List doors for role
- `DELETE /api/v1/roles/{role_id}/doors/{door_id}` - Revoke access

### Access Control
- `POST /api/v1/access/check` - Check if card can access door

See [docs/v1-api-endpoints.md](docs/v1-api-endpoints.md) for full API documentation.

---

## 🧪 Testing

The project includes comprehensive test coverage:

- **Unit Tests**: Service layer logic testing (~50+ tests)
- **Integration Tests**: API endpoint testing (~40+ tests)
- **Test Factories**: Reusable test data generation
- **Fixtures**: Database isolation and transaction rollback

See [docs/TESTING_GUIDE.md](docs/TESTING_GUIDE.md) for testing guide.

---

## 🤝 Contributing

Contributions are welcome! Please read [CONTRIBUTING.md](CONTRIBUTING.md) for details on:
- Code style guidelines
- Commit message conventions
- Testing requirements
- Pull request process

---

## 📝 License

This project is open source and available under the MIT License.