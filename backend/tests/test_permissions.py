from app.core.permissions import Permission,has_permission
def test_owner_has_all_permissions(): assert all(has_permission("owner",p) for p in Permission)
def test_sales_cannot_access_finance(): assert not has_permission("sales",Permission.FINANCE_READ) and not has_permission("sales",Permission.FINANCE_WRITE)
def test_accountant_can_access_finance_only(): assert has_permission("accountant",Permission.FINANCE_READ) and has_permission("accountant",Permission.FINANCE_WRITE) and not has_permission("accountant",Permission.USERS_WRITE)
def test_unknown_role_has_no_permissions(): assert not has_permission("unknown",Permission.LEADS_READ)
