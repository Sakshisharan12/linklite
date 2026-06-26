# LinkLite — URL Shortening & Link Analytics Platform

<div align="center">
  
  ![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white)
  ![React](https://img.shields.io/badge/React-20232A?style=for-the-badge&logo=react&logoColor=61DAFB)
  ![TypeScript](https://img.shields.io/badge/TypeScript-007ACC?style=for-the-badge&logo=typescript&logoColor=white)
  ![Tailwind CSS](https://img.shields.io/badge/Tailwind_CSS-38B2AC?style=for-the-badge&logo=tailwind-css&logoColor=white)
  ![PostgreSQL](https://img.shields.io/badge/PostgreSQL-316192?style=for-the-badge&logo=postgresql&logoColor=white)
  ![SQLite](https://img.shields.io/badge/SQLite-07405E?style=for-the-badge&logo=sqlite&logoColor=white)
  ![Redis](https://img.shields.io/badge/Redis-DC382D?style=for-the-badge&logo=redis&logoColor=white)
  ![Docker](https://img.shields.io/badge/Docker-2496ED?style=for-the-badge&logo=docker&logoColor=white)
  ![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
  ![Vite](https://img.shields.io/badge/Vite-646CFF?style=for-the-badge&logo=vite&logoColor=white)

  LinkLite is a production-grade, high-throughput URL shortener and link analytics dashboard. Built with a modern ASGI FastAPI backend, a responsive React Vite frontend, and a cache-aside Redis layer with database graceful degradation.
</div>

---

## 🏗️ Architecture & Redirection Flow

LinkLite leverages a **Cache-Aside Pattern** to minimize database query overhead for active links. When a visitor requests a redirection, the system resolves the link through Redis first. If Redis is down, the system continues running seamlessly in **graceful degradation (db-only) mode**.

```mermaid
sequenceDiagram
    autonumber
    actor Visitor
    participant Cache as Redis Cache
    participant Backend as FastAPI Server
    participant DB as SQL Database
    participant Queue as Background Worker

    Visitor->>Backend: GET /r/{short_code}
    Backend->>Cache: Fetch link metadata
    alt Cache Hit
        Cache-->>Backend: Return original URL
    else Cache Miss
        Backend->>DB: Query original URL
        DB-->>Backend: Return link metadata
        Backend->>Cache: Cache link details (24h TTL)
    end
    
    Backend->>Queue: Queue click analytics task
    Backend-->>Visitor: HTTP 302 Redirect to destination URL
    
    Note over Queue: Asynchronously parses Visitor IP,<br/>User-Agent, Location & OS metadata
    Queue->>DB: Save click record
```

---

## 🌟 Features

- **Google OAuth2 Single Sign-On (SSO)**: Natively integrated using Google Identity Services client SDK, combined with standard email/password authentication.
- **Redirection Caching**: Redis-backed low-latency redirects with auto-expiring keys.
- **Custom Aliases & Password Locks**: Create customized aliases and password-protected URLs utilizing secure `bcrypt` hashes.
- **Async Analytics Collector**: Captures visitor details (device type, operating system, web browser, referrer, country location) without blocking the redirect response.
- **Dynamic Analytics Dashboard**: Clean visual graphs showing clicks over time, browser distributions, OS market shares, device statistics, and geographical location breakdowns.
- **Premium User Experience**: Responsive layout, persisted dark/light theme, clipboard feedback, and input validation.

---

## 💻 Quick Start (Dockerless SQLite Mode)

To run the application locally using a local SQLite database and bypassing Redis:

### 1. Backend Setup
1. Navigate to the backend directory and activate your virtual environment:
   ```bash
   cd backend
   python -m venv .venv
   # Windows:
   .\.venv\Scripts\activate
   # macOS/Linux:
   source .venv/bin/activate
   ```
2. Install Python dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Set the environment variables in your local `backend/.env`:
   ```env
   DATABASE_URL="sqlite+aiosqlite:///./linklite.db"
   ENVIRONMENT="development"
   SECRET_KEY="your-super-secret-cryptographic-key"
   ```
4. Run migrations to create your SQLite file and schemas:
   ```bash
   alembic upgrade head
   ```
5. Start the backend ASGI server:
   ```bash
   uvicorn app.main:app --port 8000 --reload
   ```

### 2. Frontend Setup
1. Navigate to the frontend directory:
   ```bash
   cd ../frontend
   ```
2. Install dependencies:
   ```bash
   npm install
   ```
3. Start the Vite dev server:
   ```bash
   npm run dev -- --port 3000
   ```
   * Access the UI at `http://localhost:3000`

---

## 🐳 Running with Docker (PostgreSQL & Redis Mode)

For full cache-aside capabilities and database persistence:

1. Launch PostgreSQL and Redis containers:
   ```bash
   docker compose up -d
   ```
2. Clear/comment `DATABASE_URL` in `backend/.env` to fallback to default Postgres settings.
3. Run Alembic migrations and start uvicorn:
   ```bash
   cd backend
   alembic upgrade head
   uvicorn app.main:app --port 8000 --reload
   ```

---

## 🧪 Testing

The backend comes equipped with unit and integration tests written in `pytest`, using an isolated async SQLite in-memory instance:

```bash
cd backend
python -m pytest tests/
```
