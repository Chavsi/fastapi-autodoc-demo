# Database Models

## Overview

```
User (1) ──────> (1) Role
  │
  └──> (N) Device ──> (N) AssignmentLog
```

## Models

### User
| Field | Type | Description |
|-------|------|-------------|
| id | int | Primary key |
| email | str | Unique email |
| username | str | Unique username |
| name | str | Display name |
| hashed_password | str | Bcrypt hash |
| is_active | bool | Account active |
| role_id | int | FK to Role |
| plan_id | int | FK to Plan (optional) |
| created_at | datetime | Creation timestamp |
| updated_at | datetime | Last update |

### Role
| Field | Type | Description |
|-------|------|-------------|
| id | int | Primary key |
| name | str | admin, user, viewer |
| permissions | JSON | List of permission strings |

### Plan
| Field | Type | Description |
|-------|------|-------------|
| id | int | Primary key |
| name | str | free, pro, enterprise |
| limits | JSON | Rate limits, quotas |

### Device
| Field | Type | Description |
|-------|------|-------------|
| id | int | Primary key |
| code | str | Unique device code |
| kind | str | PC, LAPTOP, PHONE, TABLET |
| brand | str | Manufacturer |
| model | str | Model name |
| serial_number | str | Optional serial |
| assigned_to_id | int | FK to User (nullable) |
| assigned_at | datetime | Assignment timestamp |

### AssignmentLog
| Field | Type | Description |
|-------|------|-------------|
| id | int | Primary key |
| device_id | int | FK to Device |
| action | enum | ASSIGN, RELEASE |
| from_user_id | int | Previous user (nullable) |
| to_user_id | int | New user (nullable) |
| note | str | Optional note |
| timestamp | datetime | Action timestamp |
