"""
database.py - חיבור לבסיס הנתונים

🎯 תפקיד: מקים את החיבור ל-Database ויוצר את הטבלאות.

📚 מה קורה פה?
1. יוצרים "מנוע" (engine) שמתחבר ל-DB
2. יוצרים "סשן" (session) - כמו "שיחה" עם ה-DB
3. Base - הבסיס לכל המודלים שלנו

🔄 שינוי: תומך כעת ב-PostgreSQL וגם SQLite (fallback)
"""

from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import os

# =-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=
# 🔧 הגדרת כתובת בסיס הנתונים
# =-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=

# תמיכה ב-PostgreSQL (מומלץ) ו-SQLite (fallback לפיתוח מקומי)
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./tasks.db")
# מסביר: אם יש משתנה סביבה DATABASE_URL - השתמש בו
#         אחרת, השתמש בקובץ מקומי tasks.db (SQLite)
#
# 📝 דוגמאות DATABASE_URL:
# PostgreSQL: postgresql://user:password@host:port/dbname
# SQLite: sqlite:///./tasks.db

# =-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=
# 🚀 יצירת המנוע (Engine) - החיבור לDB
# =-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=

# check_same_thread=False נדרש ל-SQLite בלבד
# (מאפשר גישה מthreads שונים)
connect_args = {"check_same_thread": False} if "sqlite" in DATABASE_URL else {}

# הגדרות נוספות ל-PostgreSQL
engine_kwargs = {
    "connect_args": connect_args
}

# אם זה PostgreSQL, נוסיף pool settings למשאבים טובים יותר
if "postgresql" in DATABASE_URL:
    engine_kwargs.update({
        "pool_size": 5,          # כמות חיבורים בpool
        "max_overflow": 10,      # חיבורים נוספים במקרה צורך
        "pool_pre_ping": True,   # בדוק שהחיבור חי לפני שימוש
    })

engine = create_engine(
    DATABASE_URL,
    **engine_kwargs
)
# 💡 המנוע הוא כמו "קו טלפון" קבוע ל-DB

# =-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=
# 🗣️ SessionLocal - "שיחה" עם ה-DB
# =-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=

SessionLocal = sessionmaker(
    autocommit=False,      # לא שומר אוטומטית (נשלוט בזה בעצמנו)
    autoflush=False,       # לא שולח שינויים אוטומטית
    bind=engine            # מחובר למנוע שיצרנו
)
# 💡 כל פעם שנרצה לדבר עם ה-DB, נפתח "session"

# =-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=
# 🏗️ Base - הבסיס לכל המודלים
# =-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=

Base = declarative_base()
# 💡 כל המודלים שלנו (Task, User וכו') יירשו מזה

# =-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=
# 🔌 get_db - פונקציה שנותנת לנו "שיחה" עם ה-DB
# =-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=

def get_db():
    """
    פונקציה ש-FastAPI ישתמש בה כדי לקבל חיבור ל-DB.
    
    🔄 איך זה עובד?
    1. פותחים session חדש
    2. נותנים אותו לפונקציה שצריכה אותו
    3. סוגרים אוטומטית בסוף (גם אם הייתה שגיאה!)
    
    זה נקרא "Dependency Injection" - FastAPI עושה את זה אוטומטית!
    """
    db = SessionLocal()  # פתיחת "שיחה"
    try:
        yield db  # תן את ה-session למי שצריך
    finally:
        db.close()  # תמיד סגור בסוף! (חשוב למנוע memory leaks)


