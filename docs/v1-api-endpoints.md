# v1 API endpoints – Pure Role-Based Access Control (RBAC)
## Scope (v1)
- Admin-managed system
- No UI, API-only
- No auth complexity (assume admin auth exists)
- Focus: users, roles, doors, access check

## 1. Role Management APIs
### Create Role
```
POST /api/v1/roles
```


Body
```
{
  "name": "HR",
  "description": "Human Resources role"
}
```


### List Roles
```
GET /api/v1/roles
```

## 2. Door Management APIs
### Create Door
```
POST /api/v1/doors
```

Body
```
{
  "name": "Server Room",
  "floor": 2,
  "is_restricted": true
}
```

### List Doors
```
GET /api/v1/doors
```

## 3. Role–Door Access Mapping (Core RBAC)
### Grant Door Access to Role
```
POST /api/v1/roles/{role_id}/doors
```

Body
```
{
  "door_id": "uuid"
}
```

### Revoke Door Access from Role
```
DELETE /api/v1/roles/{role_id}/doors/{door_id}
```

### List Doors Accessible by Role
```
GET /api/v1/roles/{role_id}/doors
```

## 4 User Management APIs
### Create User
```
POST /api/v1/users
```

Body
```
{
  "name": "Rahul Sharma",
  "email": "rahul@example.com",
  "role_id": "uuid"
}
```

### List Users
```
GET /api/v1/users
```

### Update User Role (Upgrade / Downgrade)
```
PUT /api/v1/users/{user_id}/role
```

Body
```
{
  "role_id": "uuid"
}
```

### Deactivate User (Termination)
```
PATCH /api/v1/users/{user_id}/status
```

Body
```
{
  "status": "terminated"
}
```
## 5. Access Card APIs
### Assign Access Card to User
```
POST /api/v1/access-cards
```

Body
```
{
  "card_uid": "RFID123456",
  "user_id": "uuid"
}
```

### Disable Access Card
```
PATCH /api/v1/access-cards/{card_id}/disable
```

## 6. 🔐 Access Check API (Most Important)
### Check Door Access
```
POST /api/v1/access/check
```

Body
```
{
  "card_uid": "RFID123456",
  "door_id": "uuid"
}
```

Response
```
{
  "access_granted": true,
  "reason": "ROLE_HAS_ACCESS"
}
```

## Access Check Logic (v1)
Access is granted if:
- access card is active
- user status is active
- user's role is mapped to the requested door

## Design Notes

- All APIs are admin-controlled
- No user groups, attributes, or policies in v1
- Endpoint structure supports non-breaking upgrades to v2–v4