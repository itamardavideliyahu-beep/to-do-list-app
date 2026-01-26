# 📝 Task Manager - DevOps Project

אפליקציית ניהול משימות (Task Manager) מלאה עם Backend, Frontend, ו-DevOps pipeline מקצועי.

## 🎯 מטרת הפרויקט

פרויקט זה נועד ללימוד וליישום עקרונות DevOps:
- 🐳 Containerization עם Docker
- 🔄 CI/CD Pipelines
- ☸️ Kubernetes Orchestration
- 📊 Monitoring & Logging
- 🔒 Security Best Practices
- ☁️ Cloud Deployment

---

## 🏗️ ארכיטקטורה

```
┌─────────────┐      HTTP      ┌─────────────┐      SQL      ┌─────────────┐
│             │ ──────────────> │             │ ──────────────> │             │
│  Frontend   │                 │   Backend   │                 │  Database   │
│   (React)   │ <────────────── │  (FastAPI)  │ <────────────── │ (Postgres)  │
└─────────────┘      JSON       └─────────────┘     Data        └─────────────┘
```

---

## 🚀 Quick Start - הרצה מקומית

### דרישות מוקדמות:
- Docker Desktop מותקן
- Git

### הרצה:
```bash
# Clone the repository
git clone <repo-url>
cd DevOpsProject0401

# הרץ את כל האפליקציה
docker-compose up --build

# האפליקציה תהיה זמינה:
# Backend API: http://localhost:8000
# API Docs: http://localhost:8000/docs
# Frontend: http://localhost:3000 (בעתיד)
```

---

## 📚 מבנה הפרויקט

```
DevOpsProject0401/
├── backend/                 # Backend API (Python FastAPI)
│   ├── src/                # קוד המקור
│   │   ├── main.py        # נקודת כניסה
│   │   ├── models.py      # מודלים של DB
│   │   ├── schemas.py     # Pydantic schemas
│   │   ├── crud.py        # פעולות CRUD
│   │   └── database.py    # חיבור ל-DB
│   ├── tests/             # בדיקות אוטומטיות
│   ├── Dockerfile         # Docker image definition
│   └── requirements.txt   # Python dependencies
│
├── frontend/              # Frontend (בעתיד)
├── k8s/                   # Kubernetes manifests (בעתיד)
├── .github/workflows/     # CI/CD pipelines (בעתיד)
├── docker-compose.yml     # הגדרות Docker Compose
└── README.md             # המסמך הזה
```

---

## 🔧 טכנולוגיות

### Backend:
- **FastAPI** - Modern Python web framework
- **SQLAlchemy** - ORM לעבודה עם DB
- **PostgreSQL** - Production-grade database
- **Alembic** - Database migrations
- **Pydantic** - Data validation
- **Uvicorn** - ASGI server

### DevOps:
- **Docker** - Containerization
- **Docker Compose** - Multi-container orchestration
- **GitHub Actions** - CI/CD (בעתיד)
- **Kubernetes** - Container orchestration (בעתיד)
- **Prometheus + Grafana** - Monitoring (בעתיד)

---

## 📡 API Endpoints

### Health Check
```bash
GET /health
Response: {"status": "healthy"}
```

### Tasks API (בבנייה)
```bash
GET    /api/tasks         # קבל את כל המשימות
POST   /api/tasks         # צור משימה חדשה
GET    /api/tasks/{id}    # קבל משימה ספציפית
PUT    /api/tasks/{id}    # עדכן משימה
DELETE /api/tasks/{id}    # מחק משימה
```

---

## 🧪 הרצת Tests

```bash
# בתוך container
docker-compose exec backend pytest

# או מקומית (עם venv)
cd backend
python -m pytest
```

---

## 🐘 PostgreSQL Database

הפרויקט כעת משתמש ב-PostgreSQL לניהול הנתונים (במקום SQLite).

### גישה ישירה ל-Database:

```bash
# התחבר ל-PostgreSQL דרך Docker
docker-compose exec postgres psql -U taskmanager -d taskmanager_db

# פקודות שימושיות:
\dt              # הצג טבלאות
\d tasks         # פרטי טבלת tasks
SELECT * FROM tasks;   # הצג כל המשימות
\q               # יציאה
```

### Database Migrations עם Alembic:

```bash
# יצירת migration חדש (autogenerate)
docker-compose exec backend alembic revision --autogenerate -m "תיאור השינוי"

# הרצת migrations
docker-compose exec backend alembic upgrade head

# חזרה לגרסה קודמת
docker-compose exec backend alembic downgrade -1

# הצגת היסטוריית migrations
docker-compose exec backend alembic history
```

### פרטי חיבור:
- **Host:** localhost (או postgres מתוך backend container)
- **Port:** 5432
- **Database:** taskmanager_db
- **Username:** taskmanager
- **Password:** dev_password_123
- **Connection String:** `postgresql://taskmanager:dev_password_123@postgres:5432/taskmanager_db`

---

## 📖 למידה והבנה

### מה זה Models vs Schemas?
- **Models** (`models.py`) - מגדירים איך הנתונים נשמרים בבסיס הנתונים
- **Schemas** (`schemas.py`) - מגדירים איך הנתונים נראים ב-API (validation)

### למה Docker?
- ✅ עובד זהה בכל מקום (dev, staging, production)
- ✅ בידוד מוחלט בין services
- ✅ קל לשכפול ולהרצה
- ✅ ניהול תלויות פשוט

### Hot Reload בפיתוח
הפרויקט מוגדר עם volumes ו-`--reload`:
- שינויים בקוד נטענים אוטומטית
- אין צורך ב-rebuild כל פעם
- חוויית פיתוח מהירה

---

## 🐛 Troubleshooting

### Port כבר תפוס:
```bash
# Windows
netstat -ano | findstr :8000
taskkill /PID <PID> /F

# עצור את Docker Compose
docker-compose down
```

### Container לא עולה:
```bash
# בדוק logs
docker-compose logs backend

# Build מחדש
docker-compose up --build
```

---

## 🎓 שלבי הפרויקט

- [x] Setup בסיסי + Backend Health Check
- [x] CRUD API מלא
- [x] Database (PostgreSQL) + Alembic Migrations
- [ ] Frontend (React)
- [ ] Unit & Integration Tests
- [ ] CI/CD Pipeline
- [ ] Kubernetes Deployment
- [ ] Monitoring & Logging
- [ ] Security Scanning

---

## 👨‍💻 פיתוח

```bash
# צפייה ב-logs
docker-compose logs -f backend
docker-compose logs -f postgres

# כניסה ל-backend container
docker-compose exec backend bash

# כניסה ל-PostgreSQL
docker-compose exec postgres psql -U taskmanager -d taskmanager_db

# עצירה
docker-compose down

# עצירה + מחיקת volumes (מוחק את כל הנתונים!)
docker-compose down -v

# Rebuild אחרי שינוי dependencies
docker-compose up --build

# הפעלה מחדש של service ספציפי
docker-compose restart backend
```

### מבנה Services:
- **backend** - FastAPI application (Port 8000)
- **postgres** - PostgreSQL database (Port 5432)

### משתני סביבה:
```bash
DATABASE_URL=postgresql://taskmanager:dev_password_123@postgres:5432/taskmanager_db
DEBUG=true
```

---

## 📝 License

פרויקט לימודי - DevOps Training Project

---

**Built with ❤️ for DevOps Learning**


