"""Create the first WEBNEXA super administrator from interactive prompts.

Run from backend/: python create_admin.py
No default password is embedded in source code.
"""
from getpass import getpass
from sqlalchemy import select
from app.database import Base, engine, SessionLocal
from app.models import AdminUser
from app.admin_auth import hash_password

Base.metadata.create_all(bind=engine)
email = input("Super admin email: ").strip().lower()
full_name = input("Full name: ").strip()
password = getpass("Password (minimum 12 characters): ")
confirm = getpass("Confirm password: ")
if len(password) < 12 or password != confirm:
    raise SystemExit("Password mismatch or password is shorter than 12 characters.")
with SessionLocal() as db:
    if db.scalar(select(AdminUser).where(AdminUser.email == email)):
        raise SystemExit("An account with this email already exists.")
    db.add(AdminUser(email=email, full_name=full_name,
                     password_hash=hash_password(password), role="super_admin", is_active=True))
    db.commit()
print("Super administrator created.")
