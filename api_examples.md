# Примеры успешного запуска для всех ручек Variant 18 User + Personal Warehouse API

Ниже собран **пример запуска для каждой ручки**.

Порядок выполнения ручек:
1. регистрируем обычного пользователя;
2. регистрируем администратора;
3. логинимся и получаем JWT;
4. используем этот JWT для warehouse API;
5. создаём товар, делаем поступление, смотрим остатки, историю, списываем.

## Что важно перед запуском

- **User API**: `http://localhost:8001`
- **Warehouse API**: `http://localhost:8002`
- Для защищённых ручек используется заголовок:
  ```bash
  Authorization: Bearer $TOKEN
  ```
- В примерах ниже `TOKEN` получается **реальным запросом логина**, а не подставляется вручную.
- Примеры ответов — это **ожидаемые успешные ответы по swagger**. Динамические значения вроде JWT, `id`, `time` могут отличаться в живом запуске.

---

## 1) POST `/api/v1/user/create` — регистрация обычного пользователя

### Запрос
```bash
curl -X POST "http://localhost:8001/api/v1/user/create" \
  -H "Content-Type: application/json" \
  -d '{
    "login": "ivan.ivanov",
    "first_name": "Иван",
    "last_name": "Иванов",
    "email": "ivan@gmail.com",
    "password": "secret"
  }'
```

### Удачный ответ
```json
{
  "message": "Вы зарегистрированы"
}
```

---

## 2) POST `/api/v1/admin/create` — регистрация администратора

### Запрос
```bash
curl -X POST "http://localhost:8001/api/v1/admin/create" \
  -H "Content-Type: application/json" \
  -d '{
    "login": "admin",
    "first_name": "Мария",
    "last_name": "Админова",
    "email": "admin@example.com",
    "password": "secret"
  }'
```

### Удачный ответ
```json
{
  "message": "Вы зарегистрированы"
}
```

---

## 3) POST `/api/v1/login` — получение JWT-токена

### Запрос
```bash
curl -X POST "http://localhost:8001/api/v1/login" \
  -H "Content-Type: application/json" \
  -d '{
    "login": "admin",
    "password": "secret"
  }'
```

### Удачный ответ
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJhZG1pbkBleGFtcGxlLmNvbSIsInJvbGUiOiJhZG1pbiIsImlkIjo3LCJleHAiOjE3NzQ2OTYzMzZ9.s2EpJaPwcsg7i71Y3VLQxAHjn4eq6ZE6caeXgSB7qSA",
  "token_type": "Bearer"
}
```

### Удобно сохранить токен в переменную
```bash
TOKEN=$(curl -s -X POST "http://localhost:8001/api/v1/login" \
  -H "Content-Type: application/json" \
  -d '{
    "login": "admin",
    "password": "secret"
  }' | jq -r '.access_token')

echo "$TOKEN"
```

---

## 4) GET `/api/v1/user/search/login` — поиск пользователя по логину

### Запрос
```bash
curl -G "http://localhost:8001/api/v1/user/search/login" \
  --data-urlencode "login=admin"
```

### Удачный ответ
```json
{
  "user": {
    "id": 2,
    "login": "admin",
    "first_name": "Мария",
    "last_name": "Админова",
    "email": "admin@example.com",
    "role": "admin"
  }
}
```
---

## 5) GET `/api/v1/user/hello` — проверка токена обычного авторизованного пользователя

### Запрос
```bash
curl -X GET "http://localhost:8002/api/v1/user/hello" \
  -H "Authorization: Bearer $TOKEN"
```

### Удачный ответ
```json
{
  "message": "Привет, admin@example.com! Это страница для пользователей."
}
```

---

## 6) GET `/api/v1/admin/hello` — проверка токена администратора

### Запрос
```bash
curl -X GET "http://localhost:8002/api/v1/admin/hello" \
  -H "Authorization: Bearer $TOKEN"
```

### Удачный ответ
```json
{
  "message": "Привет, admin@example.com! Это страница для администраторов."
}
```

---

## 7) POST `/api/v1/product/add` — добавление товара в личный склад

### Запрос
```bash
curl -X POST "http://localhost:8002/api/v1/product/add" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "id": 5,
    "name": "Клавиатура Logitech K380"
  }'
```

### Удачный ответ
```json
{
  "message": "Товар Клавиатура Logitech K380 успешно добавлен на склад",
  "product": {
    "id": 5,
    "name": "Клавиатура Logitech K380",
    "quantity": 0,
    "receipt_history": []
  }
}
```

---

## 8) GET `/api/v1/product/search` — поиск товара по точному названию

Чтобы этот пример был успешным и содержательным, сначала создадим поступление для товара, а потом выполним поиск.

### Подготовка: создаём поступление
```bash
curl -X POST "http://localhost:8002/api/v1/receipt/create" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Клавиатура Logitech K380",
    "quantity": 7
  }'
```

### Основной запрос
```bash
curl -G "http://localhost:8002/api/v1/product/search" \
  -H "Authorization: Bearer $TOKEN" \
  --data-urlencode "name=Клавиатура Logitech K380"
```

### Удачный ответ
```json
{
  "id": 5,
  "name": "Клавиатура Logitech K380",
  "quantity": 7,
  "receipt_history": [
    {
      "name": "Клавиатура Logitech K380",
      "quantity": 7,
      "time": "28.03.2026 12:10:00"
    }
  ]
}
```

---

## 9) GET `/api/v1/product/balances` — получение остатков товаров

### Запрос
```bash
curl -X GET "http://localhost:8002/api/v1/product/balances" \
  -H "Authorization: Bearer $TOKEN"
```

### Удачный ответ
```json
[
  {
    "id": 5,
    "name": "Клавиатура Logitech K380",
    "quantity": 7
  }
]
```

---

## 10) POST `/api/v1/receipt/create` — создание поступления товара

Ниже — отдельный самостоятельный пример успешного вызова этой ручки.

### Запрос
```bash
curl -X POST "http://localhost:8002/api/v1/receipt/create" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Клавиатура Logitech K380",
    "quantity": 5
  }'
```

### Удачный ответ
```json
{
  "message": "Поступление товара Клавиатура Logitech K380 успешно создано",
  "receipt": {
    "name": "Клавиатура Logitech K380",
    "quantity": 5,
    "time": "28.03.2026 12:15:00"
  },
  "current_quantity": 12
}
```

---

## 11) GET `/api/v1/receipt/history` — получение истории поступлений

### Запрос
```bash
curl -X GET "http://localhost:8002/api/v1/receipt/history" \
  -H "Authorization: Bearer $TOKEN"
```

### Удачный ответ
```json
[
  {
    "name": "Клавиатура Logitech K380",
    "quantity": 7,
    "time": "28.03.2026 12:10:00"
  },
  {
    "name": "Клавиатура Logitech K380",
    "quantity": 5,
    "time": "28.03.2026 12:15:00"
  }
]
```

---

## 12) POST `/api/v1/product/write_off` — списание товара

### Запрос
```bash
curl -X POST "http://localhost:8002/api/v1/product/write_off" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Клавиатура Logitech K380",
    "quantity": 2
  }'
```

### Удачный ответ
```json
{
  "message": "Товар Клавиатура Logitech K380 успешно списан со склада",
  "written_off_quantity": 2,
  "current_quantity": 10
}
```

---

## Короткая итоговая последовательность команд

Если нужен быстрый сценарий без длинных пояснений, вот рабочий порядок вызовов:

```bash
curl -X POST "http://localhost:8001/api/v1/user/create" \
  -H "Content-Type: application/json" \
  -d '{
    "login": "artem.artemov",
    "first_name": "Артем",
    "last_name": "Артемов",
    "email": "artem@gmail.com",
    "password": "secret"
  }'

curl -X POST "http://localhost:8001/api/v1/admin/create" \
  -H "Content-Type: application/json" \
  -d '{
    "login": "test.admin",
    "first_name": "Максим",
    "last_name": "Огурцов",
    "email": "test_admin@example.com",
    "password": "secret"
  }'

TOKEN=$(curl -s -X POST "http://localhost:8001/api/v1/login" \
  -H "Content-Type: application/json" \
  -d '{
    "login": "test.admin",
    "password": "secret"
  }' | jq -r '.access_token')

curl -G "http://localhost:8001/api/v1/user/search/login" \
  --data-urlencode "login=test.admin"

curl -X GET "http://localhost:8002/api/v1/user/hello" \
  -H "Authorization: Bearer $TOKEN"

curl -X GET "http://localhost:8002/api/v1/admin/hello" \
  -H "Authorization: Bearer $TOKEN"

curl -X POST "http://localhost:8002/api/v1/product/add" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "id": 2,
    "name": "Комп Logitech K380"
  }'

curl -X POST "http://localhost:8002/api/v1/receipt/create" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Комп Logitech K380",
    "quantity": 7
  }'

curl -G "http://localhost:8002/api/v1/product/search" \
  -H "Authorization: Bearer $TOKEN" \
  --data-urlencode "name=Комп Logitech K380"

curl -X GET "http://localhost:8002/api/v1/product/balances" \
  -H "Authorization: Bearer $TOKEN"

curl -X POST "http://localhost:8002/api/v1/receipt/create" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Комп Logitech K380",
    "quantity": 5
  }'

curl -X GET "http://localhost:8002/api/v1/receipt/history" \
  -H "Authorization: Bearer $TOKEN"

curl -X POST "http://localhost:8002/api/v1/product/write_off" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Комп Logitech K380",
    "quantity": 2
  }'
```
