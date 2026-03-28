import sqlite3
from fastapi import APIRouter, HTTPException
from database import create_user, find_user_by_login, get_user_with_password_by_login
from auth import hash_password, verify_password, create_access_token
from models import UserCreate, UserLogin, UserCreateAdmin

router = APIRouter()


def register_user(user: UserCreate, role: str):
    existing_user = find_user_by_login(user.login)
    if existing_user:
        raise HTTPException(status_code=400, detail="Пользователь уже существует")

    try:
        create_user(
            login=user.login,
            first_name=user.first_name,
            last_name=user.last_name,
            email=user.email,
            password_hash=hash_password(user.password),
            role=role,
        )
    except sqlite3.IntegrityError:
        raise HTTPException(status_code=400, detail="Пользователь с таким логином или email уже существует")

    return {"message": "Вы зарегистрированы"}


@router.post("/api/v1/user/create", tags=["Регистрация пользователя"])
def register_regular_user(user: UserCreate):
    return register_user(user, role="user")


@router.post("/api/v1/admin/create", tags=["Регистрация пользователя"])
def register_admin_user(user: UserCreateAdmin):
    return register_user(user, role="admin")


@router.post("/api/v1/login", tags=["Авторизация пользователя (получение токена)"])
def login_user(user: UserLogin):
    db_user = get_user_with_password_by_login(user.login)
    if not db_user or not verify_password(user.password, db_user["password_hash"]):
        raise HTTPException(status_code=401, detail="Неверные учетные данные")

    token = create_access_token(db_user["email"], db_user["role"], db_user["id"])
    return {"access_token": token, "token_type": "Bearer"}


@router.get("/api/v1/user/search/login", tags=["Пользователь"])
def search_user_by_login(login: str):
    db_user = find_user_by_login(login)
    if not db_user:
        raise HTTPException(status_code=404, detail="Пользователь не существует")
    return {"user": db_user}