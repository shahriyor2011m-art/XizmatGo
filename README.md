# 🚀 XizmatGo

**"Kerakli xizmatni toping. Ishonchli mutaxassisni tanlang."**

XizmatGo — foydalanuvchilarga turli xizmat ko'rsatuvchi mutaxassislarni topish, ularning xizmatlarini ko'rish va xizmatga buyurtma berish imkonini beruvchi platforma.

![Python](https://img.shields.io/badge/Python-3.12-blue?logo=python)
![Django](https://img.shields.io/badge/Django-5.1-green?logo=django)
![DRF](https://img.shields.io/badge/DRF-3.15-red)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-blue?logo=postgresql)
![Docker](https://img.shields.io/badge/Docker-Compose-blue?logo=docker)
![Nginx](https://img.shields.io/badge/Nginx-Alpine-green?logo=nginx)

---

## 📋 Table of Contents

- [Features](#-features)
- [Tech Stack](#-tech-stack)
- [Architecture](#-architecture)
- [Project Structure](#-project-structure)
- [Installation](#-installation)
- [Environment Variables](#-environment-variables)
- [Docker Setup](#-docker-setup)
- [API Documentation](#-api-documentation)
- [Authentication](#-authentication)
- [Database](#-database)
- [Testing](#-testing)
- [AWS Deployment](#-aws-deployment)
- [Demo Accounts](#-demo-accounts)
- [Author](#-author)

---

## ✨ Features

### Customer
- 🔍 Xizmatlarni qidirish va filtrlash
- 📋 Kategoriya bo'yicha ko'rish
- 📝 Buyurtma berish
- 📊 Buyurtma holatini kuzatish
- ⭐ Review va reyting qoldirish

### Provider
- 👤 Professional profil yaratish
- 🛠️ Xizmatlarni boshqarish (CRUD)
- 📬 Buyurtmalarni ko'rish va boshqarish
- ✅ Accept / Reject / Start / Complete workflow
- 📈 Avtomatik reyting hisoblash

### Admin
- 👥 Foydalanuvchilarni boshqarish
- 📂 Kategoriyalarni boshqarish
- 📊 Barcha buyurtmalarni nazorat qilish
- 🔧 Django Admin panel

### Technical
- 🔐 JWT Authentication (access + refresh tokens)
- 🛡️ Role-based authorization (Customer / Provider / Admin)
- 🔒 Object-level permissions
- 📄 Swagger / OpenAPI documentation
- 🐳 Docker & Docker Compose
- 🌐 Nginx reverse proxy
- ✅ Automated tests
- 🔄 Status transition validation

---

## 🛠️ Tech Stack

| Technology | Version | Purpose |
|---|---|---|
| Python | 3.12+ | Programming language |
| Django | 5.1 | Web framework |
| Django REST Framework | 3.15 | REST API |
| PostgreSQL | 16 | Database |
| SimpleJWT | 5.3 | JWT authentication |
| drf-spectacular | 0.27 | Swagger/OpenAPI |
| django-filter | 24.0 | API filtering |
| Gunicorn | 22.0 | WSGI server |
| Nginx | Alpine | Reverse proxy |
| Docker | Latest | Containerization |
| Docker Compose | Latest | Container orchestration |

---

## 🏗️ Architecture

```
Client (Browser / Mobile / Postman)
          ↓
    ┌─────────────┐
    │   Nginx :80  │  ← Reverse proxy, static/media serving
    └──────┬──────┘
           ↓
    ┌─────────────┐
    │ Gunicorn     │  ← WSGI server
    │    :8000     │
    └──────┬──────┘
           ↓
    ┌─────────────┐
    │   Django     │  ← REST API + Business Logic
    │     DRF      │
    └──────┬──────┘
           ↓
    ┌─────────────┐
    │ PostgreSQL   │  ← Database (internal network only)
    │    :5432     │
    └─────────────┘
```

---

## 📁 Project Structure

```
xizmatgo/
├── config/                     # Django configuration
│   ├── settings/
│   │   ├── base.py             # Shared settings
│   │   ├── development.py      # Dev settings (SQLite, DEBUG=True)
│   │   └── production.py       # Prod settings (PostgreSQL, security)
│   ├── urls.py                 # Root URL configuration
│   ├── wsgi.py                 # WSGI entry point
│   └── asgi.py                 # ASGI entry point
│
├── apps/
│   ├── accounts/               # Custom User, JWT auth, permissions
│   ├── categories/             # Service categories
│   ├── providers/              # Provider profiles
│   ├── services/               # Service listings
│   ├── orders/                 # Order management & workflow
│   ├── reviews/                # Reviews & ratings
│   └── common/                 # Shared utilities, health check, seed data
│
├── nginx/
│   └── nginx.conf              # Nginx configuration
│
├── Dockerfile                  # Production Docker image
├── docker-compose.yml          # Container orchestration
├── entrypoint.sh               # Container startup script
├── .env.example                # Environment variables template
├── .gitignore                  # Git ignore rules
├── .dockerignore               # Docker ignore rules
├── requirements.txt            # Python dependencies
├── manage.py                   # Django management script
└── README.md                   # This file
```

---

## 🚀 Installation

### Prerequisites
- Python 3.12+
- PostgreSQL 16+ (or Docker)
- Git

### Local Development

```bash
# Clone the repository
git clone https://github.com/yourusername/xizmatgo.git
cd xizmatgo

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate     # Windows

# Install dependencies
pip install -r requirements.txt

# Copy environment variables
cp .env.example .env
# Edit .env with your settings

# Run migrations
python manage.py migrate

# Create superuser
python manage.py createsuperuser

# Seed demo data
python manage.py seed_data

# Run development server
python manage.py runserver
```

Visit: http://localhost:8000/api/docs/

---

## 🔧 Environment Variables

Copy `.env.example` to `.env` and configure:

| Variable | Description | Default |
|---|---|---|
| `SECRET_KEY` | Django secret key | Change in production! |
| `DEBUG` | Debug mode | `False` |
| `POSTGRES_DB` | Database name | `xizmatgo` |
| `POSTGRES_USER` | Database user | `xizmatgo_user` |
| `POSTGRES_PASSWORD` | Database password | Required |
| `POSTGRES_HOST` | Database host | `postgres` |
| `POSTGRES_PORT` | Database port | `5432` |
| `ALLOWED_HOSTS` | Comma-separated hosts | `localhost,127.0.0.1` |
| `CORS_ALLOWED_ORIGINS` | Comma-separated origins | - |
| `JWT_ACCESS_TOKEN_LIFETIME` | Access token (minutes) | `30` |
| `JWT_REFRESH_TOKEN_LIFETIME` | Refresh token (days) | `7` |

---

## 🐳 Docker Setup

### Quick Start

```bash
# Copy environment variables
cp .env.example .env
# Edit .env with secure passwords

# Build and start all containers
docker compose up --build -d

# Run migrations (first time)
docker compose exec backend python manage.py migrate

# Create superuser
docker compose exec backend python manage.py createsuperuser

# Seed demo data
docker compose exec backend python manage.py seed_data

# Check status
docker compose ps
```

Visit: http://localhost/api/docs/

### Container Services

| Service | Image | Port | Purpose |
|---|---|---|---|
| `backend` | Custom (Dockerfile) | 8000 (internal) | Django + Gunicorn |
| `postgres` | postgres:16-alpine | 5432 (internal) | PostgreSQL database |
| `nginx` | nginx:alpine | 80 (public) | Reverse proxy |

### Useful Commands

```bash
# View logs
docker compose logs -f backend

# Run management commands
docker compose exec backend python manage.py <command>

# Stop all containers
docker compose down

# Remove volumes (WARNING: deletes database)
docker compose down -v
```

---

## 📚 API Documentation

### Swagger UI
```
http://localhost/api/docs/
```

### ReDoc
```
http://localhost/api/redoc/
```

### OpenAPI Schema
```
http://localhost/api/schema/
```

### Main Endpoints

| Method | Endpoint | Description | Auth |
|---|---|---|---|
| POST | `/api/auth/register/` | Register user | ❌ |
| POST | `/api/auth/login/` | Login (get JWT) | ❌ |
| POST | `/api/auth/token/refresh/` | Refresh token | ❌ |
| GET | `/api/auth/me/` | Current user | ✅ |
| POST | `/api/auth/logout/` | Logout | ✅ |
| GET | `/api/categories/` | List categories | ❌ |
| GET | `/api/providers/` | List providers | ❌ |
| GET | `/api/providers/me/` | My provider profile | ✅ Provider |
| GET | `/api/services/` | List services | ❌ |
| POST | `/api/services/` | Create service | ✅ Provider |
| GET | `/api/orders/` | List my orders | ✅ |
| POST | `/api/orders/` | Create order | ✅ Customer |
| POST | `/api/orders/{id}/accept/` | Accept order | ✅ Provider |
| POST | `/api/orders/{id}/reject/` | Reject order | ✅ Provider |
| POST | `/api/orders/{id}/start/` | Start order | ✅ Provider |
| POST | `/api/orders/{id}/complete/` | Complete order | ✅ Provider |
| POST | `/api/orders/{id}/cancel/` | Cancel order | ✅ Customer |
| GET | `/api/reviews/` | List reviews | ❌ |
| POST | `/api/reviews/` | Create review | ✅ Customer |
| GET | `/api/health/` | Health check | ❌ |

---

## 🔐 Authentication

XizmatGo uses **JWT (JSON Web Token)** authentication.

### Flow

1. **Register** — `POST /api/auth/register/` → Returns user + tokens
2. **Login** — `POST /api/auth/login/` → Returns user + tokens
3. **Use Token** — Add `Authorization: Bearer <access_token>` header
4. **Refresh** — `POST /api/auth/token/refresh/` with `refresh` token
5. **Logout** — `POST /api/auth/logout/` with `refresh` token (blacklists it)

### Roles

| Role | Registration | Capabilities |
|---|---|---|
| `CUSTOMER` | Public | Order services, leave reviews |
| `PROVIDER` | Public | Manage services, handle orders |
| `ADMIN` | `createsuperuser` only | Full platform management |

---

## 🗄️ Database

### Entity Relationship

```
User (1) ──── (0..1) ProviderProfile
User (1) ──── (0..*) Order (as customer)
ProviderProfile (1) ──── (0..*) Service
ProviderProfile (1) ──── (0..*) Order (as provider)
Category (1) ──── (0..*) Service
Service (1) ──── (0..*) Order
Order (1) ──── (0..1) Review
User (1) ──── (0..*) Review (as customer)
ProviderProfile (1) ──── (0..*) Review (as provider)
```

### Order Status Workflow

```
PENDING ──→ ACCEPTED ──→ IN_PROGRESS ──→ COMPLETED
   │            │              │
   ├──→ REJECTED (terminal)    │
   │            │              │
   └──→ CANCELLED ←───────────┘
```

---

## ✅ Testing

```bash
# Run all tests
python manage.py test

# Run specific app tests
python manage.py test apps.accounts
python manage.py test apps.services
python manage.py test apps.orders
python manage.py test apps.reviews

# Run with Docker
docker compose exec backend python manage.py test
```

### Test Coverage

- ✅ User registration (success, duplicate, admin blocked, password mismatch)
- ✅ Login (success, invalid credentials)
- ✅ JWT authentication (protected endpoints, token refresh)
- ✅ Service CRUD (provider create, customer blocked)
- ✅ Service search and filtering
- ✅ Order creation and permissions
- ✅ Order status transitions (valid and invalid)
- ✅ Full order workflow
- ✅ Review on completed orders only
- ✅ Duplicate review prevention
- ✅ Rating auto-calculation

---

## ☁️ AWS Deployment

### EC2 Setup

```bash
# 1. Launch Ubuntu EC2 instance (t2.micro or t3.small)

# 2. Configure Security Groups:
#    - SSH: Port 22
#    - HTTP: Port 80
#    - HTTPS: Port 443 (for future SSL)

# 3. Connect to EC2
ssh -i your-key.pem ubuntu@your-ec2-ip

# 4. Install Docker
sudo apt-get update
sudo apt-get install -y docker.io docker-compose-plugin
sudo usermod -aG docker ubuntu
newgrp docker

# 5. Clone repository
git clone https://github.com/yourusername/xizmatgo.git
cd xizmatgo

# 6. Configure environment
cp .env.example .env
nano .env
# Set:
#   SECRET_KEY=<generate-a-secure-key>
#   DEBUG=False
#   POSTGRES_PASSWORD=<secure-password>
#   ALLOWED_HOSTS=your-ec2-ip,your-domain.com
#   CSRF_TRUSTED_ORIGINS=http://your-ec2-ip

# 7. Build and start
docker compose up --build -d

# 8. Create superuser
docker compose exec backend python manage.py createsuperuser

# 9. Seed demo data (optional)
docker compose exec backend python manage.py seed_data
```

### Access

```
Swagger: http://your-ec2-ip/api/docs/
Admin:   http://your-ec2-ip/admin/
Health:  http://your-ec2-ip/api/health/
```

### Generate Secret Key

```python
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

---

## 👤 Demo Accounts

After running `python manage.py seed_data`:

| Role | Email | Password |
|---|---|---|
| Customer | customer@demo.com | Demo12345! |
| Provider | provider1@demo.com | Demo12345! |
| Provider | provider2@demo.com | Demo12345! |
| Provider | provider3@demo.com | Demo12345! |

⚠️ **These are for development only. Change or remove in production.**

---

## 🧑‍💻 Author

**XizmatGo** — Kurs ishi loyihasi

---

## 📄 License

This project is developed for educational purposes.
