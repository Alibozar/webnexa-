import asyncio
import os
from sqlalchemy import select
from app.core.security import hash_password
from app.db import SessionLocal
from app.models.user import User

async def main() -> None:
    username=os.environ.get("OWNER_USERNAME","").strip()
    email=os.environ.get("OWNER_EMAIL","").strip().lower()
    full_name=os.environ.get("OWNER_FULL_NAME","").strip()
    password=os.environ.get("OWNER_PASSWORD","")
    if not all([username,email,full_name,password]):
        raise SystemExit("Set OWNER_USERNAME, OWNER_EMAIL, OWNER_FULL_NAME and OWNER_PASSWORD in the environment.")
    if len(password)<12:
        raise SystemExit("OWNER_PASSWORD must contain at least 12 characters.")
    async with SessionLocal() as db:
        result=await db.execute(select(User).where((User.username==username)|(User.email==email)))
        if result.scalar_one_or_none() is not None:
            raise SystemExit("An account with this username or email already exists; no changes made.")
        user=User(username=username,email=email,full_name=full_name,hashed_password=hash_password(password),role="owner",is_active=True,is_superuser=True)
        db.add(user)
        await db.commit()
        print(f"Owner account created: {username}. No password was printed.")

if __name__=="__main__":
    asyncio.run(main())
