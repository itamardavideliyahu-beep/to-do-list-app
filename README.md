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
- [ ] CRUD API מלא
- [ ] Database (PostgreSQL)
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

# כניסה ל-container
docker-compose exec backend bash

# עצירה
docker-compose down

# עצירה + מחיקת volumes
docker-compose down -v
```

---

## 📝 License

פרויקט לימודי - DevOps Training Project

---

**Built with ❤️ for DevOps Learning**


