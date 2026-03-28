import sqlite3
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException
from auth import get_current_user, is_admin
from database import (
    create_product,
    get_balances_for_user,
    get_product_by_name_for_user,
    get_receipt_history_for_user,
    write_off_product_for_user,
    create_receipt_for_user
)
from models import ProductCreate, ReceiptCreate, WriteOffCreate

router = APIRouter()


@router.get("/api/v1/user/hello", tags=["Проверка обычного пользователя"])
def user_hello(user: dict = Depends(get_current_user)):
    return {"message": f"Привет, {user['email']}! Это страница для пользователей."}


@router.get("/api/v1/admin/hello", tags=["Проверка администратора"])
def admin_hello(admin: dict = Depends(is_admin)):
    return {"message": f"Привет, {admin['email']}! Это страница для администраторов."}


@router.post("/api/v1/product/add", tags=["Товары"])
def add_product(product: ProductCreate, user: dict = Depends(get_current_user)):
    try:
        new_product = create_product(owner_id=user["id"], product_id=product.id, name=product.name)
    except sqlite3.IntegrityError as e:
        error_text = str(e)

        if "FOREIGN KEY constraint failed" in error_text:
            raise HTTPException(
                status_code=400,
                detail="Пользователь из токена отсутствует в базе warehouse-сервиса"
            )

        if "UNIQUE constraint failed" in error_text:
            raise HTTPException(
                status_code=400,
                detail="Товар с таким id или названием уже существует в вашем складе"
            )

        raise HTTPException(status_code=400, detail=f"Ошибка целостности БД: {error_text}")

    return {
        "message": f"Товар {product.name} успешно добавлен на склад",
        "product": new_product,
    }

@router.get("/api/v1/product/search", tags=["Товары"])
def search_product_by_name(name: str, user: dict = Depends(get_current_user)):
    """Поиск товара строго по названию в личном складе пользователя"""
    product = get_product_by_name_for_user(owner_id=user["id"], name=name)
    if not product:
        raise HTTPException(status_code=404, detail="Такого товара на вашем складе нет")

    return product


@router.get("/api/v1/product/balances", tags=["Товары"])
def get_product_balances(user: dict = Depends(get_current_user)):
    """Получение остатков товаров личного склада пользователя"""
    return get_balances_for_user(owner_id=user["id"])


@router.post("/api/v1/receipt/create", tags=["Поступления"])
def create_receipt(receipt: ReceiptCreate, user: dict = Depends(get_current_user)):
    """Создание поступления товара в личный склад пользователя"""
    if receipt.quantity < 1:
        raise HTTPException(status_code=400, detail="Значение количества товара должно быть строго больше 0")

    current_time = datetime.now().strftime("%d.%m.%Y %H:%M:%S")

    try:
        result = create_receipt_for_user(
            owner_id=user["id"],
            product_name=receipt.name,
            quantity=receipt.quantity,
            current_time=current_time,
        )
    except ValueError as exc:
        if str(exc) == "NOT_FOUND":
            raise HTTPException(status_code=404, detail="На вашем складе товара с таким названием нет")
        raise

    return {
        "message": f"Поступление товара {receipt.name} успешно создано",
        "receipt": result["receipt"],
        "current_quantity": result["current_quantity"],
    }


@router.get("/api/v1/receipt/history", tags=["Поступления"])
def get_receipt_history(user: dict = Depends(get_current_user)):
    """Получение истории поступлений личного склада пользователя"""
    return get_receipt_history_for_user(owner_id=user["id"])


@router.post("/api/v1/product/write_off", tags=["Товары"])
def write_off_product(write_off: WriteOffCreate, user: dict = Depends(get_current_user)):
    """Списание товара со склада пользователя"""
    if write_off.quantity < 1:
        raise HTTPException(status_code=400, detail="Значение количества товара должно быть строго больше 0")

    try:
        result = write_off_product_for_user(
            owner_id=user["id"],
            product_name=write_off.name,
            quantity=write_off.quantity,
        )
    except ValueError as exc:
        error_code = str(exc)
        if error_code == "NOT_FOUND":
            raise HTTPException(status_code=404, detail="Такого товара нет на вашем складе")
        if error_code == "EMPTY_STOCK":
            raise HTTPException(status_code=400, detail="Товар закончился на складе")
        if error_code == "INSUFFICIENT_STOCK":
            raise HTTPException(status_code=400, detail="Недостаточно товара на складе для списания")
        raise

    return {
        "message": f"Товар {write_off.name} успешно списан со склада",
        "written_off_quantity": result["written_off_quantity"],
        "current_quantity": result["current_quantity"],
    }