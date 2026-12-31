from enum import StrEnum

class Permission(StrEnum):
    USERS_READ = "users:read"
    USERS_WRITE = "users:write"
    LEADS_READ = "leads:read"
    LEADS_WRITE = "leads:write"
    PROJECTS_READ = "projects:read"
    PROJECTS_WRITE = "projects:write"
    FINANCE_READ = "finance:read"
    FINANCE_WRITE = "finance:write"
    CLIENT_PORTAL_READ = "client_portal:read"
    CLIENT_PORTAL_WRITE = "client_portal:write"
    SETTINGS_WRITE = "settings:write"
    AUDIT_READ = "audit:read"

ROLE_PERMISSIONS: dict[str, set[Permission]] = {
    "owner": set(Permission),
    "admin": set(Permission),
    "manager": {Permission.USERS_READ, Permission.LEADS_READ, Permission.LEADS_WRITE, Permission.PROJECTS_READ, Permission.PROJECTS_WRITE, Permission.FINANCE_READ},
    "sales": {Permission.LEADS_READ, Permission.LEADS_WRITE, Permission.PROJECTS_READ},
    "developer": {Permission.PROJECTS_READ, Permission.PROJECTS_WRITE},
    "accountant": {Permission.FINANCE_READ, Permission.FINANCE_WRITE, Permission.PROJECTS_READ},
    "client": {Permission.CLIENT_PORTAL_READ, Permission.CLIENT_PORTAL_WRITE},
}

def has_permission(role: str, permission: Permission) -> bool:
    return permission in ROLE_PERMISSIONS.get(role, set())
