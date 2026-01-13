"""
test_api.py - בדיקות אוטומטיות ל-API

🎯 תפקיד: לוודא שכל endpoints עובדים כמו שצריך.

🧪 למה Tests חשובים?
- מגלים באגים לפני שמשתמשים רואים
- מאפשרים לשנות קוד בביטחון (regression)
- תיעוד חי של איך ה-API עובד
- חלק מ-CI/CD pipeline

💡 pytest = כלי לבדיקות אוטומטיות ב-Python
"""

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from src.main import app
from src.database import Base, get_db

# =-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=
# 🗄️ Setup - בסיס נתונים לבדיקות
# =-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=

# יצירת DB בזיכרון בלבד (מהיר, נקי בכל בדיקה)
SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"
# :memory: = בזיכרון RAM, לא בקובץ (מהיר ונקי!)

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False}
)

TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# יצירת הטבלאות
Base.metadata.create_all(bind=engine)

# =-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=
# 🔧 Dependency Override - להשתמש ב-DB של בדיקות
# =-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=

def override_get_db():
    """
    פונקציה שמחליפה את get_db האמיתי
    כך שהבדיקות לא ישתמשו ב-DB האמיתי
    """
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()

# החלף את get_db ב-API
app.dependency_overrides[get_db] = override_get_db

# =-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=
# 🧪 Test Client - "דפדפן מזויף"
# =-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=

client = TestClient(app)
# TestClient = מאפשר לשלוח requests ל-API בלי להריץ שרת אמיתי

# =-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=
# ✅ Tests - הבדיקות
# =-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=

def test_health_check():
    """
    בודק שה-health endpoint עובד.
    
    🎯 מה בודקים:
    - הendpoint מגיב
    - מחזיר status 200
    - הJSON תקין
    """
    response = client.get("/health")
    
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"
    assert "timestamp" in response.json()
    assert "version" in response.json()


def test_read_root():
    """
    בודק את דף הבית.
    """
    response = client.get("/")
    
    assert response.status_code == 200
    assert "message" in response.json()
    assert "version" in response.json()


def test_create_task():
    """
    בודק יצירת משימה חדשה.
    
    🎯 מה בודקים:
    - אפשר ליצור משימה
    - מחזיר status 201 (Created)
    - המשימה מקבלת ID
    - ברירות מחדל עובדות (completed=False)
    """
    task_data = {
        "title": "Test Task",
        "description": "This is a test",
        "priority": "high"
    }
    
    response = client.post("/api/tasks", json=task_data)
    
    assert response.status_code == 201
    
    data = response.json()
    assert data["title"] == task_data["title"]
    assert data["description"] == task_data["description"]
    assert data["priority"] == task_data["priority"]
    assert data["completed"] == False  # ברירת מחדל
    assert "id" in data
    assert "created_at" in data


def test_create_task_minimal():
    """
    בודק יצירת משימה עם שדות מינימליים (רק title).
    """
    task_data = {
        "title": "Minimal Task"
    }
    
    response = client.post("/api/tasks", json=task_data)
    
    assert response.status_code == 201
    assert response.json()["title"] == "Minimal Task"
    assert response.json()["priority"] == "medium"  # ברירת מחדל


def test_create_task_invalid():
    """
    בודק שאי-אפשר ליצור משימה בלי title.
    
    🎯 מה בודקים:
    - Validation עובד
    - מחזיר status 422 (Unprocessable Entity)
    """
    task_data = {
        "description": "No title!"
    }
    
    response = client.post("/api/tasks", json=task_data)
    
    assert response.status_code == 422  # Validation error


def test_read_tasks():
    """
    בודק קריאת רשימת משימות.
    """
    # צור כמה משימות
    client.post("/api/tasks", json={"title": "Task 1"})
    client.post("/api/tasks", json={"title": "Task 2"})
    
    # קרא את הרשימה
    response = client.get("/api/tasks")
    
    assert response.status_code == 200
    
    data = response.json()
    assert "tasks" in data
    assert "total" in data
    assert len(data["tasks"]) >= 2


def test_read_task():
    """
    בודק קריאת משימה אחת לפי ID.
    """
    # צור משימה
    create_response = client.post(
        "/api/tasks",
        json={"title": "Specific Task"}
    )
    task_id = create_response.json()["id"]
    
    # קרא אותה
    response = client.get(f"/api/tasks/{task_id}")
    
    assert response.status_code == 200
    assert response.json()["id"] == task_id
    assert response.json()["title"] == "Specific Task"


def test_read_task_not_found():
    """
    בודק מה קורה כשמבקשים משימה שלא קיימת.
    
    🎯 מה בודקים:
    - מחזיר 404 Not Found
    - הודעת שגיאה ברורה
    """
    response = client.get("/api/tasks/99999")
    
    assert response.status_code == 404


def test_update_task():
    """
    בודק עדכון משימה.
    """
    # צור משימה
    create_response = client.post(
        "/api/tasks",
        json={"title": "Original Title"}
    )
    task_id = create_response.json()["id"]
    
    # עדכן אותה
    update_data = {
        "title": "Updated Title",
        "completed": True
    }
    response = client.put(f"/api/tasks/{task_id}", json=update_data)
    
    assert response.status_code == 200
    assert response.json()["title"] == "Updated Title"
    assert response.json()["completed"] == True


def test_update_task_partial():
    """
    בודק עדכון חלקי (רק שדה אחד).
    """
    # צור משימה
    create_response = client.post(
        "/api/tasks",
        json={"title": "Original", "priority": "low"}
    )
    task_id = create_response.json()["id"]
    
    # עדכן רק completed
    response = client.put(
        f"/api/tasks/{task_id}",
        json={"completed": True}
    )
    
    assert response.status_code == 200
    assert response.json()["completed"] == True
    assert response.json()["title"] == "Original"  # לא השתנה
    assert response.json()["priority"] == "low"  # לא השתנה


def test_delete_task():
    """
    בודק מחיקת משימה.
    """
    # צור משימה
    create_response = client.post(
        "/api/tasks",
        json={"title": "To Delete"}
    )
    task_id = create_response.json()["id"]
    
    # מחק אותה
    response = client.delete(f"/api/tasks/{task_id}")
    
    assert response.status_code == 204  # No Content
    
    # בדוק שהיא באמת נמחקה
    get_response = client.get(f"/api/tasks/{task_id}")
    assert get_response.status_code == 404


def test_delete_task_not_found():
    """
    בודק מה קורה כשמנסים למחוק משימה שלא קיימת.
    """
    response = client.delete("/api/tasks/99999")
    
    assert response.status_code == 404


def test_statistics():
    """
    בודק את endpoint הסטטיסטיקות.
    """
    response = client.get("/api/stats")
    
    assert response.status_code == 200
    
    data = response.json()
    assert "total" in data
    assert "completed" in data
    assert "pending" in data
    assert "by_priority" in data


# =-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=
# 🎓 איך להריץ את הבדיקות?
# =-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=
#
# מקומית (עם venv):
# cd backend
# python -m pytest
#
# בDocker:
# docker-compose exec backend pytest
#
# עם coverage (כיסוי קוד):
# pytest --cov=src --cov-report=html
#
# verbose (מפורט):
# pytest -v
#
# בדיקה ספציפית:
# pytest test_api.py::test_create_task
#
# =-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=
# 💡 TDD - Test Driven Development
# =-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=
#
# 1. כתוב test לפיצ'ר חדש (נכשל כי הקוד לא קיים)
# 2. כתוב מינימום קוד שגורם ל-test לעבור
# 3. שפר את הקוד (refactor)
# 4. הרץ tests שוב - וודא שעובד
# 5. חזור ל-1
#
# ✅ יתרונות:
# - קוד מתוכנן יותר טוב
# - פחות באגים
# - ביטחון לשנות קוד
# - תיעוד חי
#
# =-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=


