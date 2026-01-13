"""
crud.py - פעולות CRUD על המשימות

🎯 תפקיד: כל הפונקציות שמדברות עם בסיס הנתונים.

📝 CRUD = Create, Read, Update, Delete
┌────────┬─────────────┬────────────────────────────────┐
│ Action │ HTTP Method │ מה עושה?                       │
├────────┼─────────────┼────────────────────────────────┤
│ Create │ POST        │ יוצר משימה חדשה                │
│ Read   │ GET         │ מחזיר משימות (אחת או כולן)     │
│ Update │ PUT/PATCH   │ מעדכן משימה קיימת              │
│ Delete │ DELETE      │ מוחק משימה                     │
└────────┴─────────────┴────────────────────────────────┘

💡 למה קובץ נפרד?
   - שמירה על סדר (separation of concerns)
   - קל לבדוק (testing)
   - ניתן לשימוש חוזר
"""

from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List, Optional
from . import models, schemas

# =-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=
# 📖 READ - קריאת נתונים מה-DB
# =-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=

def get_task(db: Session, task_id: int) -> Optional[models.Task]:
    """
    מחזיר משימה אחת לפי ID.
    
    Args:
        db: Session - החיבור לבסיס הנתונים
        task_id: int - מזהה המשימה
    
    Returns:
        Task object או None אם לא נמצא
    
    💡 דוגמה:
        task = get_task(db, task_id=5)
        if task:
            print(task.title)
        else:
            print("משימה לא נמצאה")
    """
    return db.query(models.Task).filter(models.Task.id == task_id).first()
    # 🔍 מסביר:
    # db.query(models.Task) = "תביא לי משימות"
    # .filter(id == task_id) = "רק עם ID הזה"
    # .first() = "תן לי את הראשונה (או None אם אין)"


def get_tasks(
    db: Session,
    skip: int = 0,
    limit: int = 100,
    completed: Optional[bool] = None,
    priority: Optional[str] = None
) -> List[models.Task]:
    """
    מחזיר רשימת משימות עם אפשרות לסינון.
    
    Args:
        db: Session - חיבור ל-DB
        skip: int - כמה משימות לדלג (לpagination)
        limit: int - מקסימום משימות להחזיר
        completed: bool - סנן לפי סטטוס (אופציונלי)
        priority: str - סנן לפי עדיפות (אופציונלי)
    
    Returns:
        רשימת משימות
    
    💡 דוגמאות:
        # כל המשימות:
        tasks = get_tasks(db)
        
        # רק משימות שהושלמו:
        tasks = get_tasks(db, completed=True)
        
        # רק משימות דחופות שלא הושלמו:
        tasks = get_tasks(db, completed=False, priority="urgent")
        
        # pagination - משימות 10-20:
        tasks = get_tasks(db, skip=10, limit=10)
    """
    # מתחילים עם query בסיסי
    query = db.query(models.Task)
    
    # מוסיפים פילטרים אם צוינו
    if completed is not None:
        query = query.filter(models.Task.completed == completed)
    
    if priority is not None:
        query = query.filter(models.Task.priority == priority)
    
    # מיין לפי תאריך יצירה (החדשות ביותר ראשונות)
    query = query.order_by(models.Task.created_at.desc())
    
    # החל skip ו-limit
    return query.offset(skip).limit(limit).all()
    # 🔍 מסביר:
    # .offset(skip) = דלג על X משימות ראשונות
    # .limit(limit) = תן לי מקסימום Y משימות
    # .all() = תן לי רשימה של כולן


def get_tasks_count(db: Session, completed: Optional[bool] = None) -> int:
    """
    מחזיר כמה משימות יש (עם אפשרות לסינון).
    
    💡 שימושי לסטטיסטיקות:
        total = get_tasks_count(db)
        completed_count = get_tasks_count(db, completed=True)
        pending = total - completed_count
    """
    query = db.query(func.count(models.Task.id))
    
    if completed is not None:
        query = query.filter(models.Task.completed == completed)
    
    return query.scalar()  # מחזיר מספר בודד

# =-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=
# ✍️ CREATE - יצירת נתונים חדשים
# =-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=

def create_task(db: Session, task: schemas.TaskCreate) -> models.Task:
    """
    יוצר משימה חדשה בבסיס הנתונים.
    
    Args:
        db: Session - חיבור ל-DB
        task: TaskCreate schema - הנתונים של המשימה החדשה
    
    Returns:
        המשימה שנוצרה (כולל ID ו-timestamps)
    
    💡 תהליך:
        1. המשתמש שולח JSON → FastAPI ממיר ל-TaskCreate schema
        2. אנחנו ממירים ל-Task model
        3. שומרים בDB
        4. מחזירים למשתמש (FastAPI ממיר בחזרה ל-JSON)
    
    📝 דוגמה:
        task_data = TaskCreate(title="לקנות חלב", priority="high")
        new_task = create_task(db, task_data)
        print(f"נוצרה משימה #{new_task.id}")
    """
    # המרה מ-schema (Pydantic) ל-model (SQLAlchemy)
    db_task = models.Task(
        title=task.title,
        description=task.description,
        priority=task.priority,
        # completed=False  ← אוטומטי בזכות default במודל
        # id, created_at, updated_at ← נוצרים אוטומטית
    )
    
    # שלבי שמירה:
    db.add(db_task)           # הוסף למאגר (staging)
    db.commit()               # שמור בפועל (כמו Git commit!)
    db.refresh(db_task)       # רענן כדי לקבל את ה-ID והtimestamps
    
    return db_task
    # 💡 עכשיו db_task יש לו ID (שנוצר אוטומטית) ואפשר להחזיר אותו

# =-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=
# 🔄 UPDATE - עדכון נתונים קיימים
# =-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=

def update_task(
    db: Session,
    task_id: int,
    task_update: schemas.TaskUpdate
) -> Optional[models.Task]:
    """
    מעדכן משימה קיימת.
    
    Args:
        db: Session - חיבור ל-DB
        task_id: int - ID של המשימה לעדכן
        task_update: TaskUpdate schema - השדות לעדכן
    
    Returns:
        המשימה המעודכנת או None אם לא נמצאה
    
    💡 שים לב: רק שדות שהמשתמש שלח מתעדכנים!
        אם שלח רק {"completed": true} - רק זה ישתנה.
    
    📝 דוגמה:
        update_data = TaskUpdate(completed=True)
        task = update_task(db, task_id=5, task_update=update_data)
        if task:
            print(f"משימה {task.id} סומנה כהושלמה!")
    """
    # מצא את המשימה
    db_task = get_task(db, task_id)
    
    if db_task is None:
        return None  # משימה לא נמצאה
    
    # עדכן רק שדות שצוינו (exclude_unset=True)
    update_data = task_update.model_dump(exclude_unset=True)
    # 🔍 מסביר:
    # model_dump() = המר schema ל-dictionary
    # exclude_unset=True = רק שדות שהמשתמש שלח (לא None)
    
    # עדכן כל שדה
    for field, value in update_data.items():
        setattr(db_task, field, value)
    # 💡 setattr(obj, "title", "חדש") = obj.title = "חדש"
    
    db.commit()
    db.refresh(db_task)
    
    return db_task

# =-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=
# 🗑️ DELETE - מחיקת נתונים
# =-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=

def delete_task(db: Session, task_id: int) -> bool:
    """
    מוחק משימה מבסיס הנתונים.
    
    Args:
        db: Session - חיבור ל-DB
        task_id: int - ID של המשימה למחוק
    
    Returns:
        True אם נמחקה, False אם לא נמצאה
    
    ⚠️ זהירות: מחיקה היא לצמיתות!
    
    📝 דוגמה:
        if delete_task(db, task_id=5):
            print("משימה נמחקה בהצלחה")
        else:
            print("משימה לא נמצאה")
    """
    db_task = get_task(db, task_id)
    
    if db_task is None:
        return False  # לא נמצאה
    
    db.delete(db_task)  # מחק
    db.commit()         # שמור את המחיקה
    
    return True

# =-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=
# 📊 STATISTICS - סטטיסטיקות
# =-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=

def get_tasks_statistics(db: Session) -> dict:
    """
    מחזיר סטטיסטיקות על המשימות.
    
    Returns:
        Dictionary עם מידע סטטיסטי
    
    📝 דוגמה:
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
    total = get_tasks_count(db)
    completed = get_tasks_count(db, completed=True)
    pending = get_tasks_count(db, completed=False)
    
    # ספירה לפי priority
    priorities = db.query(
        models.Task.priority,
        func.count(models.Task.id)
    ).group_by(models.Task.priority).all()
    
    by_priority = {priority: count for priority, count in priorities}
    
    return {
        "total": total,
        "completed": completed,
        "pending": pending,
        "by_priority": by_priority
    }

# =-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=
# 💭 למה קובץ CRUD נפרד?
# =-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=
#
# ✅ יתרונות:
# 1. ארגון - כל הפעולות על DB במקום אחד
# 2. בדיקות - קל לבדוק כל פונקציה בנפרד
# 3. שימוש חוזר - אותה פונקציה יכולה לשמש מספר endpoints
# 4. תחזוקה - שינוי בlogic של DB במקום אחד
#
# ❌ בלי CRUD file:
#    כל ה-database logic בפנים של main.py → בלגן!
#
# =-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=


