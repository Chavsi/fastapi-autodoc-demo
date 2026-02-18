# RBAC (Role-Based Access Control)

## Roles

| Role | Description | Permissions |
|------|-------------|-------------|
| admin | Full access | * |
| user | Standard user | devices:read, devices:assign, logs:read |
| viewer | Read only | devices:read, logs:read |

## Permission Format

```
resource:action
```

Examples:
- `devices:read` - View devices
- `devices:write` - Create/update devices
- `devices:delete` - Delete devices
- `devices:assign` - Assign/release devices
- `users:read` - View users
- `users:write` - Create/update users
- `logs:read` - View assignment logs

## Usage

### Dependency Injection

```python
from app.core.rbac import require_permission

@router.get("/devices")
def list_devices(
    _: None = Depends(require_permission("devices:read")),
    service: DeviceService = Depends(get_device_service),
):
    return service.get_all()
```

### Decorator (alternative)

```python
from app.core.rbac import has_permission

@router.delete("/devices/{id}")
@has_permission("devices:delete")
def delete_device(id: int):
    ...
```

## Plans (Decoupled)

Plans are separate from roles. A user can have:
- Role: `user` (what they CAN do)
- Plan: `pro` (limits and quotas)

| Plan | Rate Limit | Max Devices | Features |
|------|------------|-------------|----------|
| free | 100/hour | 10 | Basic |
| pro | 1000/hour | 100 | + Export, + API |
| enterprise | unlimited | unlimited | + SSO, + Audit |
