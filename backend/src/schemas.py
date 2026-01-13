"""
schemas.py - הגדרת המבנה של הנתונים ב-API

🎯 תפקיד: מגדיר איך הנתונים נראים כש"נוסעים" ברשת (API).

🔍 ההבדל מ-Models:
┌─────────────────┬──────────────────────────┬──────────────────────────┐
│                 │ Models (models.py)       │ Schemas (schemas.py)     │
├─────────────────┼──────────────────────────┼──────────────────────────┤
│ איפה?           │ בבסיס הנתונים (DB)       │ ב-API (JSON)             │
│ מתי משתמשים?    │ שמירה/שליפה מ-DB         │ שליחה/קבלה ברשת          │
│ מי יוצר?        │ SQLAlchemy               │ Pydantic                 │
│ מה כולל?        │ כל השדות הטכניים         │ רק מה שהמשתמש צריך       │
└─────────────────┴──────────────────────────┴──────────────────────────┘

💡 דוגמה:
   Model יכול לכלול: id, password_hash, internal_flags
   Schema יכלול רק: id, username, email (בלי secrets!)
"""

from pydantic import BaseModel, Field, ConfigDict
from typing import Optional
from datetime import datetime

# =-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=
# 📥 TaskCreate - מה המשתמש שולח כשיוצר משימה חדשה
# =-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=

class TaskCreate(BaseModel):
    """
    Schema ליצירת משימה חדשה.
    
    🔒 שים לב: אין פה id! אין created_at!
    למה? כי המשתמש לא אמור לשלוח את אלו - המערכת תייצר!
    
    📝 דוגמת Request:
    POST /api/tasks
    {
        "title": "לקנות חלב",
        "description": "חלב 3% מהסופר",
        "priority": "high"
    }
    """
    
    title: str = Field(
        ...,  # ... = שדה חובה (required)
        min_length=1,
        max_length=200,
        description="כותרת המשימה",
        examples=["לקנות חלב", "לסיים פרויקט DevOps"]
    )
    # 💡 Field מאפשר לנו להוסיף validations והסברים
    
    description: Optional[str] = Field(
        None,  # None = ברירת מחדל (אופציונלי)
        max_length=2000,
        description="תיאור מפורט של המשימה (אופציונלי)"
    )
    # 💡 Optional[str] = יכול להיות str או None
    
    priority: Optional[str] = Field(
        "medium",  # ברירת מחדל
        pattern="^(low|medium|high|urgent)$",  # רק ערכים אלו מותרים!
        description="רמת עדיפות: low, medium, high, urgent"
    )
    # 💡 pattern = regex validation - רק ערכים ספציפיים

# =-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=
# 🔄 TaskUpdate - מה המשתמש שולח כשמעדכן משימה
# =-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=

class TaskUpdate(BaseModel):
    """
    Schema לעדכון משימה קיימת.
    
    🔓 שים לב: הכל אופציונלי!
    למה? כי המשתמש יכול לעדכן רק שדה אחד, לא חייב הכל.
    
    📝 דוגמת Request:
    PUT /api/tasks/1
    {
        "completed": true
    }
    או:
    {
        "title": "לקנות חלב ולחם",
        "priority": "urgent"
    }
    """
    
    title: Optional[str] = Field(
        None,
        min_length=1,
        max_length=200
    )
    
    description: Optional[str] = Field(
        None,
        max_length=2000
    )
    
    completed: Optional[bool] = Field(
        None,
        description="האם המשימה הושלמה?"
    )
    
    priority: Optional[str] = Field(
        None,
        pattern="^(low|medium|high|urgent)$"
    )

# =-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=
# 📤 TaskResponse - מה המערכת מחזירה למשתמש
# =-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=

class TaskResponse(BaseModel):
    """
    Schema להחזרת משימה למשתמש.
    
    ✅ שים לב: כאן יש הכל! כולל id, created_at
    למה? כי המשתמש צריך לראות את המידע המלא.
    
    📝 דוגמת Response:
    GET /api/tasks/1
    {
        "id": 1,
        "title": "לקנות חלב",
        "description": "חלב 3%",
        "completed": false,
        "priority": "high",
        "created_at": "2026-01-04T10:30:00",
        "updated_at": "2026-01-04T10:30:00"
    }
    """
    
    id: int = Field(
        ...,
        description="מזהה ייחודי של המשימה"
    )
    
    title: str
    description: Optional[str] = None
    completed: bool
    priority: str
    
    created_at: datetime = Field(
        ...,
        description="מתי המשימה נוצרה"
    )
    
    updated_at: datetime = Field(
        ...,
        description="מתי המשימה עודכנה לאחרונה"
    )
    
    # ═══════════════════════════════════════════════════════════
    # ⚙️ הגדרות של Pydantic
    # ═══════════════════════════════════════════════════════════
    model_config = ConfigDict(
        from_attributes=True,  # מאפשר המרה מ-SQLAlchemy model
        json_schema_extra={
            "example": {
                "id": 1,
                "title": "לקנות חלב",
                "description": "חלב 3% מהסופר",
                "completed": False,
                "priority": "high",
                "created_at": "2026-01-04T10:30:00",
                "updated_at": "2026-01-04T10:30:00"
            }
        }
    )
    # 💡 from_attributes=True = Pydantic יכול לקחת SQLAlchemy object
    #    ולהמיר אותו אוטומטית ל-JSON!

# =-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=
# 📊 TaskList - רשימת משימות
# =-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=

class TaskList(BaseModel):
    """
    Schema להחזרת רשימת משימות.
    
    📝 דוגמת Response:
    GET /api/tasks
    {
        "tasks": [...],
        "total": 10,
        "completed": 3,
        "pending": 7
    }
    """
    
    tasks: list[TaskResponse]
    total: int = Field(
        ...,
        description="סה״כ משימות"
    )
    completed: int = Field(
        ...,
        description="כמה משימות הושלמו"
    )
    pending: int = Field(
        ...,
        description="כמה משימות ממתינות"
    )

# =-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=
# ✅ HealthCheck - סטטוס האפליקציה
# =-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=

class HealthCheck(BaseModel):
    """
    Schema לבדיקת תקינות (Health Check).
    חשוב ל-Kubernetes, monitoring וכו'.
    
    📝 דוגמת Response:
    GET /health
    {
        "status": "healthy",
        "timestamp": "2026-01-04T10:30:00",
        "version": "1.0.0"
    }
    """
    
    status: str = Field(
        ...,
        pattern="^(healthy|unhealthy|degraded)$",
        description="מצב האפליקציה"
    )
    
    timestamp: datetime = Field(
        ...,
        description="זמן הבדיקה"
    )
    
    version: str = Field(
        default="1.0.0",
        description="גרסת האפליקציה"
    )

# =-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=
# 💭 למה Pydantic חשוב? דוגמה:
# =-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=
#
# ❌ בלי Pydantic:
#    data = request.json()
#    if not isinstance(data.get("title"), str):  # 😫 בדיקות ידניות
#        return {"error": "title must be string"}
#    if len(data["title"]) > 200:
#        return {"error": "title too long"}
#    # עוד הרבה בדיקות...
#
# ✅ עם Pydantic:
#    task = TaskCreate(**data)  # אוטומטית בודק הכל!
#    # אם יש בעיה - Pydantic זורק שגיאה ברורה
#    # אם הכל תקין - task מוכן לשימוש!
#
# =-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=


