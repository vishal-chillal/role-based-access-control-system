# Role-Based Access Control System (Office Access Management)

## 📌 Problem Statement
Design and implement a REST API-based system to manage physical access
control in an office using access cards and door readers.

The system allows administrators to:
- Create users and assign access cards
- Define doors across multiple floors
- Group users and doors
- Control who can access which doors
- Add or revoke access dynamically

## 🏢 Office Layout
- Floor 1: Main Gate, Back Gate, HR Room, Coffee Room, Admin Room
- Floor 2: Main Gate, Back Gate, Terrace Gate, Finance Room, Server Room

## 👥 User Types
- Admin
- HR
- Management Staff
- Employees (Intern / Full-time)
- Contractors (Cleaning, Catering)

## 🎯 Key Use Cases
- Grant access when a new user joins
- Revoke access when a user leaves
- Upgrade access beyond default role permissions
- Centralized admin control

---

## 🧱 Design Evolution (Versioned Approach)

### v1 – Pure RBAC
- User → Role → Doors
- Simple role-based access control

### v2 – RBAC + Groups
- User Groups and Door Groups
- Flexible access assignments

### v3 – RBAC + ABAC
- Attribute-based access (department, floor, time)

### v4 – Policy Engine
- Central policy evaluation for access decisions

---

## 🛠 Tech Stack (Planned)
- Python
- FastAPI
- PostgreSQL
- SQLAlchemy
- JWT Authentication

---

## 📈 Goal of This Project
- Demonstrate clean system design
- Show evolution of access control models
- Build interview-ready, production-grade REST APIs

## Getting Started

```bash
./scripts/setup_env.sh
uvicorn app.main:app --reload
python -m scripts.seed_data
```