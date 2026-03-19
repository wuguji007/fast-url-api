# Fast URL API — 短網址服務

以 **FastAPI + PostgreSQL + Docker** 建構的 RESTful API 服務，部署於 AWS EC2。
專注於後端架構設計，涵蓋資料庫建模、容器化部署與雲端上線的完整流程。

## 線上 Demo

Swagger UI：[http://3.112.5.226:8000/docs](http://3.112.5.226:8000/docs)

---

## 技術棧

| 類別 | 技術 |
|------|------|
| 框架 | FastAPI 0.111 |
| 語言 | Python 3.12 |
| 資料庫 | PostgreSQL 16 |
| ORM | SQLAlchemy 2.0 |
| 資料驗證 | Pydantic v2 |
| 容器化 | Docker + Docker Compose |
| 雲端部署 | AWS EC2 (Ubuntu 22.04) |

---

## 專案架構

```
fast-url-api/
├── app/
│   ├── __init__.py
│   ├── main.py        # FastAPI 入口、路由定義
│   ├── models.py      # SQLAlchemy 資料表模型
│   ├── schemas.py     # Pydantic 請求/回應 Schema
│   ├── crud.py        # 資料庫操作封裝
│   └── database.py    # DB 連線與 Session 管理
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
└── .env
```

---

## API 端點

| Method | Path | 說明 | Status Code |
|--------|------|------|-------------|
| `POST` | `/shorten` | 將長網址轉換為短碼 | 201 |
| `GET` | `/{short_code}` | 重新導向至原始網址 | 301 |
| `GET` | `/info/{short_code}` | 查詢點擊次數與建立時間 | 200 |

---

## 後端設計重點

### 1. 分層架構（Layered Architecture）

將程式碼拆分為 `models`、`schemas`、`crud`、`main` 四層，各層職責單一：

- `models.py` — 定義資料表結構，與資料庫直接對應
- `schemas.py` — 使用 Pydantic 驗證 API 輸入輸出，與 ORM 層完全分離
- `crud.py` — 封裝所有資料庫操作，讓路由層保持乾淨
- `main.py` — 只負責路由定義與依賴注入

### 2. 依賴注入（Dependency Injection）

透過 FastAPI 的 `Depends` 機制管理資料庫 Session 生命週期，確保每個請求結束後 Session 自動關閉，避免連線洩漏：

```python
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
```

### 3. 短碼唯一性保證

使用隨機英數字組合生成 6 碼短碼（62^6 ≈ 568 億種組合），並在資料庫層設定 `unique=True` 索引，搭配程式層的碰撞重試迴圈，確保短碼唯一：

```python
def _generate_code(length: int = 6) -> str:
    chars = string.ascii_letters + string.digits
    return "".join(random.choices(chars, k=length))
```

### 4. 點擊次數統計

每次短網址被存取時自動累計 `clicks` 欄位，可透過 `/info/{short_code}` 查詢，展示 API 的狀態追蹤能力。

### 5. Docker Compose 多容器編排

使用 `healthcheck` 確保 PostgreSQL 完全就緒後，API 容器才啟動，避免啟動時序問題（race condition）：

```yaml
depends_on:
  db:
    condition: service_healthy
```

---

## 本地開發

### 環境需求

- Docker Desktop 20.x+
- Docker Compose 2.x+

### 啟動步驟

```bash
# 1. Clone 專案
git clone https://github.com/wuguji007/fast-url-api.git
cd fast-url-api

# 2. 建立環境變數
echo "DATABASE_URL=postgresql://user:password@db:5432/urldb" > .env
echo "BASE_URL=http://localhost:8000" >> .env

# 3. 啟動服務
docker compose up --build

# 4. 開啟 Swagger UI
# http://localhost:8000/docs
```

### 測試 API

```bash
# 縮短網址
curl -X POST http://localhost:8000/shorten \
  -H "Content-Type: application/json" \
  -d '{"url": "https://www.google.com"}'

# 查詢統計
curl http://localhost:8000/info/{short_code}
```

---

## 部署架構

```
使用者請求
    │
    ▼
AWS EC2 (Ubuntu 22.04)
    │
    ├── Docker Container: FastAPI (Port 8000)
    │       └── uvicorn ASGI server
    │
    └── Docker Container: PostgreSQL 16
            └── pgdata volume（資料持久化）
```

- Security Group 開放 Port 8000 對外提供 API
- PostgreSQL 僅限容器內部網路存取，不對外暴露
- 資料透過 Docker Volume 持久化，容器重啟不遺失資料
