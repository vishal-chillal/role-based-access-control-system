# v1 Database Schema – Pure Role-Based Access Control (RBAC)

**Status**: Complete for v1  
**Last Updated**: January 2026

## Tables

## 1.roles 
Defines what access level a user has

| Column      | Type       | Notes                  |
| ----------- | ---------- | ---------------------- |
| id          | UUID / INT | PK                     |
| name        | string     | Admin, HR, Intern, etc |
| description | string     |                        |
| created_at  | timestamp  |                        |


## 2.users
Represents any person (employee, HR, admin, contractor)

| Column     | Type       | Notes                          |
| ---------- | ---------- | ------------------------------ |
| id         | UUID / INT | PK                             |
| name       | string     |                                |
| email      | string     | unique                         |
| role_id    | FK         | → roles.id                     |
| status     | enum       | active / inactive / terminated |
| created_at | timestamp  |                                |

## 3.doors
Represents a physical access point

| Column        | Type       | Notes                  |
| ------------- | ---------- | ---------------------- |
| id            | UUID / INT | PK                     |
| name          | string     | Main Gate, Server Room |
| floor         | int        | 1 or 2                 |
| is_restricted | boolean    | server/finance         |
| created_at    | timestamp  |                        |

## 4.role_door_access
Defines *which role can access which door*

| Column  | Type       | Notes      |
| ------- | ---------- | ---------- |
| id      | UUID / INT | PK         |
| role_id | FK         | → roles.id |
| door_id | FK         | → doors.id |

## 5.access_cards
Represents physical card assigned to a user

| Column    | Type       | Notes                  |
| --------- | ---------- | ---------------------- |
| id        | UUID / INT | PK                     |
| card_uid  | string     | RFID / NFC UID         |
| user_id   | FK         | → users.id             |
| is_active | boolean    | disable on termination |
| issued_at | timestamp  |                        |

------------------------------------------------------------------------------


# Entity Relationships (Logical)
- A User has exactly one Role
- A Role can be assigned to many Users
- A Role can access many Doors
- A Door can be accessed by many Roles
- A User is assigned one Access Card
- An Access Card belongs to exactly one User

## Relationship Mapping

- users.role_id → roles.id  
- role_door_access.role_id → roles.id  
- role_door_access.door_id → doors.id  
- access_cards.user_id → users.id


------------------------------------------------------------------------------


# 🔐 Access Flow (v1 – Pure RBAC)
## Access Flow

1. User taps access card on door reader
2. System reads card_uid from access card
3. System fetches associated User
4. User role is identified
5. System checks role-door mapping
6. Access is granted or denied

card_uid → access_card → user → role → role_door_access → door → decision

### Access Decision Rule

Access is granted if:
- access card is active
- user status is active
- user's role has access to the requested door


## Constraints & Assumptions
- Each user has exactly one role in v1
- Each user can have only one active access card
- Time-based or conditional access is out of scope for v1

---

## Related Documentation

- [ARCHITECTURE.md](ARCHITECTURE.md) – System design and components
- [ROADMAP.md](ROADMAP.md) – v2-v4 schema evolution
- [v1-api-endpoints.md](v1-api-endpoints.md) – API reference
- [v1-todo.md](v1-todo.md) – Implementation checklist

