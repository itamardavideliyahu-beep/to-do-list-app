"""
main.py - נקודת הכניסה לאפליקציה

🎯 תפקיד: זה הקובץ שמריץ את כל האפליקציה!

🔄 תהליך:
1. FastAPI מתעורר
2. מאזין לבקשות HTTP על פורט 8000
3. כשמגיעה בקשה → מפנה ל-endpoint המתאים
4. מחזיר תשובה למשתמש

💡 זה כמו קבלן באולם אירועים:
   - מקבל אורחים (requests)
   - מפנה אותם לאזור הנכון (endpoints)
   - מביא להם מה שביקשו (responses)
"""

from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime

# ייבוא המודולים שלנו
from . import models, schemas, crud
from .database import engine, get_db, Base

# =-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=
# 🗄️ יצירת הטבלאות בבסיס הנתונים
# =-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=

# יוצר את כל הטבלאות (אם הן לא קיימות)
Base.metadata.create_all(bind=engine)
# 💡 זה קורה פעם אחת כשהאפליקציה עולה
# בעתיד נשתמש ב-Alembic למיגרציות

# =-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=
# 🚀 יצירת האפליקציה
# =-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=

app = FastAPI(
    title="Task Manager API",
    description="REST API לניהול משימות - פרויקט DevOps",
    version="1.0.0",
    docs_url="/docs",        # Swagger UI - תיעוד אינטראקטיבי
    redoc_url="/redoc"       # ReDoc - תיעוד חלופי
)
# 💡 FastAPI יוצר לך תיעוד אוטומטי! כנס ל-http://localhost:8000/docs

# =-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=
# 🌐 CORS - אפשר ל-Frontend לדבר איתנו
# =-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=

# CORS = Cross-Origin Resource Sharing
# בלי זה, דפדפן חוסם בקשות מ-Frontend ל-Backend!
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],         # כרגע מאפשר מכל מקום (בproduction נגביל!)
    allow_credentials=True,
    allow_methods=["*"],         # GET, POST, PUT, DELETE וכו'
    allow_headers=["*"],         # כל הheaders
)
# ⚠️ בproduction: allow_origins=["https://yourdomain.com"] (לא "*")

# =-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-════=-=-=-=-=-=-=-=-=
# 🏥 HEALTH CHECK - האם האפליקציה חיה?
# =-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=

@app.get(
    "/health",
    response_model=schemas.HealthCheck,
    tags=["Health"],
    summary="בדיקת תקינות",
    description="Endpoint לבדיקה שהאפליקציה עובדת (חשוב ל-Kubernetes!)"
)
def health_check():
    """
    בודק שהאפליקציה חיה ותקינה.
    
    🎯 שימושים:
    - Kubernetes liveness probe
    - Monitoring systems (Prometheus)
    - Load balancers
    
    📝 Response:
    {
        "status": "healthy",
        "timestamp": "2026-01-04T10:30:00",
        "version": "1.0.0"
    }
    """
    return schemas.HealthCheck(
        status="healthy",
        timestamp=datetime.utcnow(),
        version="1.0.0"
    )

# =-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=
# 📝 TASKS ENDPOINTS
# =-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=

# ─────────────────────────────────────────────────────────────────
# 📖 GET /api/tasks - קבל את כל המשימות
# ─────────────────────────────────────────────────────────────────

@app.get(
    "/api/tasks",
    response_model=schemas.TaskList,
    tags=["Tasks"],
    summary="קבל רשימת משימות",
    description="מחזיר את כל המשימות עם אפשרות לסינון"
)
def read_tasks(
    skip: int = 0,
    limit: int = 100,
    completed: bool = None,
    priority: str = None,
    db: Session = Depends(get_db)
):
    """
    מחזיר רשימת משימות.
    
    🔍 Parameters:
    - skip: כמה משימות לדלג (לpagination)
    - limit: מקסימום משימות להחזיר
    - completed: סנן לפי סטטוס (true/false)
    - priority: סנן לפי עדיפות (low/medium/high/urgent)
    
    📝 דוגמאות:
    - GET /api/tasks → כל המשימות
    - GET /api/tasks?completed=false → רק משימות לא גמורות
    - GET /api/tasks?priority=high → רק דחופות
    - GET /api/tasks?skip=10&limit=10 → משימות 10-20
    
    💡 Depends(get_db):
       FastAPI אוטומטית מזריק (inject) את חיבור ה-DB!
       אין צורך לפתוח/לסגור ידנית - FastAPI עושה את זה.
    """
    # קבל את המשימות
    tasks = crud.get_tasks(
        db,
        skip=skip,
        limit=limit,
        completed=completed,
        priority=priority
    )
    
    # קבל סטטיסטיקות
    total = crud.get_tasks_count(db)
    completed_count = crud.get_tasks_count(db, completed=True)
    pending = total - completed_count
    
    return schemas.TaskList(
        tasks=tasks,
        total=total,
        completed=completed_count,
        pending=pending
    )

# ─────────────────────────────────────────────────────────────────
# 🔍 GET /api/tasks/{task_id} - קבל משימה ספציפית
# ─────────────────────────────────────────────────────────────────

@app.get(
    "/api/tasks/{task_id}",
    response_model=schemas.TaskResponse,
    tags=["Tasks"],
    summary="קבל משימה לפי ID",
    description="מחזיר משימה אחת ספציפית"
)
def read_task(
    task_id: int,
    db: Session = Depends(get_db)
):
    """
    מחזיר משימה אחת לפי ID.
    
    📝 דוגמה:
    - GET /api/tasks/5 → משימה מספר 5
    
    ⚠️ אם המשימה לא נמצאה → 404 Not Found
    """
    task = crud.get_task(db, task_id=task_id)
    
    if task is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"משימה #{task_id} לא נמצאה"
        )
    
    return task

# ─────────────────────────────────────────────────────────────────
# ➕ POST /api/tasks - צור משימה חדשה
# ─────────────────────────────────────────────────────────────────

@app.post(
    "/api/tasks",
    response_model=schemas.TaskResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["Tasks"],
    summary="צור משימה חדשה",
    description="יוצר משימה חדשה במערכת"
)
def create_task(
    task: schemas.TaskCreate,
    db: Session = Depends(get_db)
):
    """
    יוצר משימה חדשה.
    
    📝 Request Body:
    {
        "title": "לקנות חלב",
        "description": "חלב 3%",
        "priority": "high"
    }
    
    📤 Response: (201 Created)
    {
        "id": 10,
        "title": "לקנות חלב",
        "description": "חלב 3%",
        "completed": false,
        "priority": "high",
        "created_at": "2026-01-04T10:30:00",
        "updated_at": "2026-01-04T10:30:00"
    }
    
    💡 task: schemas.TaskCreate:
       FastAPI אוטומטית:
       1. מקבל את ה-JSON
       2. בודק validation (באמצעות Pydantic)
       3. ממיר ל-TaskCreate object
       אם יש שגיאה → 422 Unprocessable Entity
    """
    return crud.create_task(db=db, task=task)

# ─────────────────────────────────────────────────────────────────
# 🔄 PUT /api/tasks/{task_id} - עדכן משימה
# ─────────────────────────────────────────────────────────────────

@app.put(
    "/api/tasks/{task_id}",
    response_model=schemas.TaskResponse,
    tags=["Tasks"],
    summary="עדכן משימה",
    description="מעדכן משימה קיימת"
)
def update_task(
    task_id: int,
    task_update: schemas.TaskUpdate,
    db: Session = Depends(get_db)
):
    """
    מעדכן משימה קיימת.
    
    📝 Request Body (כל השדות אופציונליים):
    {
        "title": "לקנות חלב ולחם",
        "completed": true,
        "priority": "urgent"
    }
    
    💡 אפשר לעדכן רק שדה אחד:
    {
        "completed": true
    }
    
    ⚠️ אם המשימה לא נמצאה → 404 Not Found
    """
    task = crud.update_task(db, task_id=task_id, task_update=task_update)
    
    if task is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"משימה #{task_id} לא נמצאה"
        )
    
    return task

# ─────────────────────────────────────────────────────────────────
# 🗑️ DELETE /api/tasks/{task_id} - מחק משימה
# ─────────────────────────────────────────────────────────────────

@app.delete(
    "/api/tasks/{task_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    tags=["Tasks"],
    summary="מחק משימה",
    description="מוחק משימה מהמערכת"
)
def delete_task(
    task_id: int,
    db: Session = Depends(get_db)
):
    """
    מוחק משימה לצמיתות.
    
    📤 Response: 204 No Content (אין גוף בתשובה)
    
    ⚠️ אם המשימה לא נמצאה → 404 Not Found
    """
    success = crud.delete_task(db, task_id=task_id)
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"משימה #{task_id} לא נמצאה"
        )
    
    # 204 לא מחזיר תוכן (FastAPI מטפל בזה אוטומטית)
    return None

# ─────────────────────────────────────────────────────────────────
# 📊 GET /api/stats - סטטיסטיקות
# ─────────────────────────────────────────────────────────────────

@app.get(
    "/api/stats",
    tags=["Statistics"],
    summary="סטטיסטיקות משימות",
    description="מחזיר מידע סטטיסטי על המשימות"
)
def get_statistics(db: Session = Depends(get_db)):
    """
    מחזיר סטטיסטיקות על המשימות.
    
    📝 Response:
    {
        "total": 10,
        "completed": 3,
        "pending": 7,
        "by_priority": {
            "low": 2,
            "medium": 5,
            "high": 2,
            "urgent": 1
        }
    }
    """
    return crud.get_tasks_statistics(db)

# =-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=
# 🏠 ROOT ENDPOINT
# =-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=

@app.get(
    "/",
    tags=["Root"],
    summary="דף הבית",
    description="מידע בסיסי על ה-API"
)
def root():
    """
    דף הבית של ה-API.
    מחזיר מידע בסיסי ולינקים לתיעוד.
    """
    return {
        "message": "Task Manager API",
        "version": "1.0.0",
        "docs": "/docs",
        "redoc": "/redoc",
        "health": "/health"
    }

# =-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=
# 🎯 נקודות למידה חשובות:
# =-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-════=-=-=-=-=-=-=-=-=
#
# 1️⃣ @app.get("/path") - decorator שמגדיר endpoint
#    כל פונקציה = endpoint אחד
#
# 2️⃣ response_model=schemas.XYZ - FastAPI ממיר אוטומטית ל-JSON
#    גם בודק שהתשובה תואמת ל-schema!
#
# 3️⃣ Depends(get_db) - Dependency Injection
#    FastAPI מזריק אוטומטית את חיבור ה-DB
#
# 4️⃣ HTTPException - לזרוק שגיאות (404, 400 וכו')
#
# 5️⃣ tags=["Tasks"] - לקיבוץ ב-documentation
#
# 6️⃣ כל הvalidation אוטומטי בזכות Pydantic!
#
# =-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=

# 🎓 איך להריץ:
# uvicorn src.main:app --reload --host 0.0.0.0 --port 8000
#          │    │    │      │         │           │
#          │    │    │      │         │           └─ פורט
#          │    │    │      │         └─ האזן לכל הכתובות
#          │    │    │      └─ טען מחדש בשינויים (פיתוח)
#          │    │    └─ המשתנה app מקובץ main
#          │    └─ הקובץ main.py
#          └─ התיקייה src


