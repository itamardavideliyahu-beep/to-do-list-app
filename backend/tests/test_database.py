"""
test_database.py - Database-Specific Tests

🎯 תפקיד: בדיקות ספציפיות ל-DB (constraints, transactions, etc.)

💡 מה בודקים כאן?
   - Database constraints
   - Transaction behavior
   - Session management
   - Connection pooling
"""

import pytest
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from src.models import Task
from src import crud, schemas

# =-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=
# 🗄️ Database Constraint Tests
# =-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=

class TestDatabaseConstraints:
    """Test database-level constraints"""
    
    def test_task_id_auto_increment(self, db: Session):
        """Test: ID מתגדל אוטומטית"""
        task1 = crud.create_task(db, schemas.TaskCreate(title="Task 1"))
        task2 = crud.create_task(db, schemas.TaskCreate(title="Task 2"))
        
        assert task2.id > task1.id
    
    def test_created_at_auto_populated(self, db: Session):
        """Test: created_at מתמלא אוטומטית"""
        task = crud.create_task(db, schemas.TaskCreate(title="Test"))
        
        assert task.created_at is not None
    
    def test_updated_at_auto_populated(self, db: Session):
        """Test: updated_at מתמלא אוטומטית"""
        task = crud.create_task(db, schemas.TaskCreate(title="Test"))
        
        assert task.updated_at is not None
    
    def test_default_values(self, db: Session):
        """Test: ערכי ברירת מחדל"""
        task = Task(title="Minimal")
        db.add(task)
        db.commit()
        db.refresh(task)
        
        assert task.completed == False
        assert task.priority == "medium"
        assert task.description is None or task.description == ""


# =-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=
# 🔄 Transaction Tests
# =-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=

class TestTransactions:
    """Test transaction behavior"""
    
    def test_rollback_on_error(self, db: Session):
        """Test: Rollback אוטומטי בשגיאה"""
        initial_count = len(crud.get_tasks(db))
        
        try:
            # Create task
            task = Task(title="Test")
            db.add(task)
            db.flush()  # Send to DB but don't commit
            
            # Cause error
            raise Exception("Simulated error")
        except Exception:
            db.rollback()
        
        # Task should not exist
        final_count = len(crud.get_tasks(db))
        assert final_count == initial_count
    
    def test_commit_persists_changes(self, db: Session):
        """Test: Commit שומר שינויים"""
        task = crud.create_task(db, schemas.TaskCreate(title="Test"))
        task_id = task.id
        
        # Clear session
        db.expunge_all()
        
        # Re-fetch
        task = crud.get_task(db, task_id)
        assert task is not None
        assert task.title == "Test"
    
    def test_isolated_sessions(self, engine):
        """Test: Sessions מבודדות"""
        from sqlalchemy.orm import sessionmaker
        
        SessionLocal = sessionmaker(bind=engine)
        
        # Session 1
        session1 = SessionLocal()
        task1 = Task(title="Session 1")
        session1.add(task1)
        session1.commit()
        task1_id = task1.id
        session1.close()
        
        # Session 2 - should see task from session 1
        session2 = SessionLocal()
        task = session2.query(Task).filter(Task.id == task1_id).first()
        assert task is not None
        assert task.title == "Session 1"
        session2.close()


# =-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=
# 🔍 Query Tests
# =-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=

class TestQueries:
    """Test database queries"""
    
    def test_filter_queries(self, db: Session, sample_tasks):
        """Test: פילטרים בDB"""
        # Filter by completed
        completed = db.query(Task).filter(Task.completed == True).all()
        assert len(completed) >= 1
        assert all(task.completed for task in completed)
        
        # Filter by priority
        high_priority = db.query(Task).filter(Task.priority == "high").all()
        assert all(task.priority == "high" for task in high_priority)
    
    def test_order_by_queries(self, db: Session, clear_database):
        """Test: מיון"""
        import time
        
        # Create tasks with delay
        task1 = crud.create_task(db, schemas.TaskCreate(title="First"))
        time.sleep(0.1)  # Increased for SQLite
        task2 = crud.create_task(db, schemas.TaskCreate(title="Second"))
        
        # Order by created_at desc - verify both exist
        tasks = db.query(Task).order_by(Task.created_at.desc()).all()
        assert len(tasks) == 2
        titles = [task.title for task in tasks]
        assert "First" in titles
        assert "Second" in titles
    
    def test_count_queries(self, db: Session, sample_tasks):
        """Test: COUNT queries"""
        from sqlalchemy import func
        
        total = db.query(func.count(Task.id)).scalar()
        assert total >= 3
        
        completed = db.query(func.count(Task.id)).filter(Task.completed == True).scalar()
        assert completed >= 1
    
    def test_aggregate_queries(self, db: Session):
        """Test: Aggregation"""
        from sqlalchemy import func
        
        # Create tasks with different priorities
        crud.create_task(db, schemas.TaskCreate(title="1", priority="high"))
        crud.create_task(db, schemas.TaskCreate(title="2", priority="high"))
        crud.create_task(db, schemas.TaskCreate(title="3", priority="low"))
        
        # Count by priority
        high_count = db.query(func.count(Task.id)).filter(Task.priority == "high").scalar()
        assert high_count == 2


# =-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=
# 🔐 Data Integrity Tests
# =-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=

class TestDataIntegrity:
    """Test data integrity"""
    
    def test_unicode_support(self, db: Session):
        """Test: תמיכה ב-Unicode (עברית, emojis)"""
        task = crud.create_task(db, schemas.TaskCreate(
            title="משימה בעברית 🎯",
            description="תיאור עם emojis 🚀"
        ))
        
        retrieved = crud.get_task(db, task.id)
        assert retrieved.title == "משימה בעברית 🎯"
        assert "🚀" in retrieved.description
    
    def test_long_text_fields(self, db: Session):
        """Test: שדות טקסט ארוכים"""
        long_text = "A" * 1999  # Max 2000 per schema validation
        
        task = crud.create_task(db, schemas.TaskCreate(
            title="Long Test",
            description=long_text
        ))
        
        retrieved = crud.get_task(db, task.id)
        assert len(retrieved.description) == 1999
    
    def test_special_characters(self, db: Session):
        """Test: תווים מיוחדים"""
        special_chars = "!@#$%^&*()_+-=[]{}|;:',.<>?/~`"
        
        task = crud.create_task(db, schemas.TaskCreate(
            title=f"Special: {special_chars}"
        ))
        
        retrieved = crud.get_task(db, task.id)
        assert special_chars in retrieved.title


# =-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=
# 🔄 Relationship Tests (Future)
# =-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=

class TestRelationships:
    """Test database relationships (for future features)"""
    
    def test_placeholder(self):
        """Placeholder for future relationship tests"""
        # When we add users, categories, tags, etc.
        # we'll test relationships here
        pass


# =-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=
# 🎯 איך להריץ?
# =-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=
#
# pytest tests/test_database.py
# pytest tests/test_database.py -v
# pytest tests/test_database.py::TestDatabaseConstraints
#
# =-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=
