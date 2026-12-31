from typing import Annotated
from fastapi import APIRouter, Depends, HTTPException, Request, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import select, or_
from sqlalchemy.ext.asyncio import AsyncSession
from starlette.concurrency import run_in_threadpool
from app.api.deps import get_current_user, require_permission
from app.core.config import settings
from app.core.permissions import Permission
from app.core.security import DUMMY_PASSWORD_HASH, create_access_token, hash_password, verify_password
from app.services.login_throttle import clear_login_failures, is_login_blocked, record_login_failure
from app.db import get_db
from app.models.user import User
from app.schemas.auth import TokenResponse, UserCreate, UserRead

router=APIRouter(prefix="/auth",tags=["authentication"])

@router.post("/token",response_model=TokenResponse)
async def login(
    request: Request,
    form: Annotated[OAuth2PasswordRequestForm,Depends()],
    db: Annotated[AsyncSession,Depends(get_db)]
) -> TokenResponse:
    client_host = request.client.host if request.client else "unknown"
    if await is_login_blocked(db, form.username, client_host):
        raise HTTPException(status_code=401,detail="Incorrect username or password",headers={"WWW-Authenticate":"Bearer"})
    result=await db.execute(select(User).where(User.username==form.username))
    user=result.scalar_one_or_none()
    valid=await run_in_threadpool(verify_password,form.password,user.hashed_password if user else DUMMY_PASSWORD_HASH)
    if user is None or not valid or not user.is_active:
        await record_login_failure(db, form.username, client_host)
        raise HTTPException(status_code=401,detail="Incorrect username or password",headers={"WWW-Authenticate":"Bearer"})
    await clear_login_failures(db, form.username, client_host)
    token=create_access_token(user.id,user.role)
    return TokenResponse(access_token=token,expires_in=settings.jwt_access_token_minutes*60)

@router.get("/me",response_model=UserRead)
async def me(user: Annotated[User,Depends(get_current_user)]) -> User: return user

@router.post("/users",response_model=UserRead,status_code=status.HTTP_201_CREATED)
async def create_team_user(payload: UserCreate,db: Annotated[AsyncSession,Depends(get_db)],actor: Annotated[User,Depends(require_permission(Permission.USERS_WRITE))]) -> User:
    if actor.role!="owner" and not actor.is_superuser: raise HTTPException(status_code=403,detail="Only the owner can create team accounts")
    existing=await db.execute(select(User).where(or_(User.username==payload.username,User.email==str(payload.email).lower())))
    if existing.scalar_one_or_none() is not None: raise HTTPException(status_code=409,detail="Username or email already exists")
    hashed=await run_in_threadpool(hash_password,payload.password)
    user=User(username=payload.username,email=str(payload.email).lower(),full_name=payload.full_name,hashed_password=hashed,role=payload.role,is_active=True)
    db.add(user); await db.commit(); await db.refresh(user); return user
