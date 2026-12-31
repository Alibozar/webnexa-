from typing import Annotated
from uuid import UUID
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jwt.exceptions import InvalidTokenError
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.security import decode_access_token
from app.db import get_db
from app.models.user import User
from app.core.permissions import Permission, has_permission
oauth2_scheme=OAuth2PasswordBearer(tokenUrl="/api/v1/auth/token")
async def get_current_user(token: Annotated[str,Depends(oauth2_scheme)],db: Annotated[AsyncSession,Depends(get_db)]) -> User:
    error=HTTPException(status_code=401,detail="Invalid authentication credentials",headers={"WWW-Authenticate":"Bearer"})
    try:
        payload=decode_access_token(token); user_id=UUID(payload.get("sub",""))
    except (InvalidTokenError,RuntimeError,ValueError,TypeError):
        raise error
    result=await db.execute(select(User).where(User.id==user_id))
    user=result.scalar_one_or_none()
    if user is None or not user.is_active: raise error
    return user
def require_permission(permission: Permission):
    async def checker(user: Annotated[User,Depends(get_current_user)]) -> User:
        if not has_permission(user.role,permission) and not user.is_superuser:
            raise HTTPException(status_code=403,detail="Insufficient permissions")
        return user
    return checker
