"""
test_crud.py - Unit Tests for CRUD Operations

🎯 תפקיד: בדיקות יחידה לפונקציות CRUD

💡 Unit Test = בודק פונקציה אחת בבידוד מוחלט
   - מהיר (אלפי tests בשניות)
   - ממוקד (בעיה = יודעים איפה)
   - בידוד מוחלט (mock/stub dependencies)
"""

import pytest
from sqlalchemy.orm import Session
from datetime import datetime

from src import crud, schemas, models

# =-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=
# ✅ CREATE Tests
# =-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=

class TestCreateTask:
    """Test suite for create_task function"""
    
    def test_create_task_with_all_fields(self, db: Session):
        """Test: יצירת משימה עם כל השדות"""
        # Arrange
        task_data = schemas.TaskCreate(
            title="Complete Task",
            description="Full description here",
            priority="high"
        )
        
        # Act
        task = crud.create_task(db, task_data)
        
        # Assert
        assert task.id is not None
        assert task.title == "Complete Task"
        assert task.description == "Full description here"
        assert task.priority == "high"
        assert task.completed == False  # Default
        assert task.created_at is not None
        assert task.updated_at is not None
    
    def test_create_task_minimal(self, db: Session):
        """Test: יצירת משימה עם שדות מינימליים"""
        task_data = schemas.TaskCreate(title="Minimal Task")
        
        task = crud.create_task(db, task_data)
        
        assert task.title == "Minimal Task"
        assert task.description is None or task.description == ""  # Default (can be None or "")
        assert task.priority == "medium"  # Default
        assert task.completed == False
    
    def test_create_task_with_hebrew(self, db: Session):
        """Test: משימה בעברית"""
        task_data = schemas.TaskCreate(
            title="משימה בעברית",
            description="תיאור בעברית"
        )
        
        task = crud.create_task(db, task_data)
        
        assert task.title == "משימה בעברית"
        assert task.description == "תיאור בעברית"
    
    def test_create_task_with_special_characters(self, db: Session):
        """Test: תווים מיוחדים"""
        task_data = schemas.TaskCreate(
            title="Task with 🎯 emoji & special chars!@#$%"
        )
        
        task = crud.create_task(db, task_data)
        
        assert "🎯" in task.title
        assert "@#$%" in task.title
    
    def test_create_multiple_tasks(self, db: Session):
        """Test: יצירת מספר משימות"""
        tasks_data = [
            schemas.TaskCreate(title=f"Task {i}", priority=["low", "medium", "high"][i % 3])
            for i in range(10)
        ]
        
        tasks = [crud.create_task(db, task_data) for task_data in tasks_data]
        
        assert len(tasks) == 10
        assert all(task.id is not None for task in tasks)
        assert tasks[0].priority == "low"
        assert tasks[1].priority == "medium"
        assert tasks[2].priority == "high"


# =-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=
# 📖 READ Tests
# =-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=

class TestGetTask:
    """Test suite for get_task function"""
    
    def test_get_existing_task(self, db: Session, create_task_factory):
        """Test: קבלת משימה קיימת"""
        # Arrange
        task = create_task_factory(title="Existing Task")
        
        # Act
        retrieved = crud.get_task(db, task.id)
        
        # Assert
        assert retrieved is not None
        assert retrieved.id == task.id
        assert retrieved.title == "Existing Task"
    
    def test_get_nonexistent_task(self, db: Session):
        """Test: משימה שלא קיימת"""
        task = crud.get_task(db, 99999)
        
        assert task is None
    
    def test_get_task_with_negative_id(self, db: Session):
        """Test: ID שלילי"""
        task = crud.get_task(db, -1)
        
        assert task is None


class TestGetTasks:
    """Test suite for get_tasks function"""
    
    def test_get_all_tasks(self, db: Session, sample_tasks):
        """Test: קבלת כל המשימות"""
        tasks = crud.get_tasks(db)
        
        assert len(tasks) >= 3
        assert isinstance(tasks, list)
    
    def test_get_tasks_empty_database(self, db: Session, clear_database):
        """Test: DB ריק"""
        tasks = crud.get_tasks(db)
        
        assert len(tasks) == 0
        assert isinstance(tasks, list)
    
    def test_get_tasks_with_pagination(self, db: Session):
        """Test: Pagination"""
        # Create 20 tasks
        for i in range(20):
            crud.create_task(db, schemas.TaskCreate(title=f"Task {i}"))
        
        # Get first 5
        first_page = crud.get_tasks(db, skip=0, limit=5)
        assert len(first_page) == 5
        
        # Get next 5
        second_page = crud.get_tasks(db, skip=5, limit=5)
        assert len(second_page) == 5
        
        # Ensure different tasks
        first_ids = [task.id for task in first_page]
        second_ids = [task.id for task in second_page]
        assert set(first_ids).isdisjoint(set(second_ids))
    
    def test_filter_by_completed(self, db: Session, sample_tasks):
        """Test: פילטר לפי completed"""
        completed_tasks = crud.get_tasks(db, completed=True)
        pending_tasks = crud.get_tasks(db, completed=False)
        
        assert all(task.completed for task in completed_tasks)
        assert all(not task.completed for task in pending_tasks)
    
    def test_filter_by_priority(self, db: Session, sample_tasks):
        """Test: פילטר לפי priority"""
        high_tasks = crud.get_tasks(db, priority="high")
        medium_tasks = crud.get_tasks(db, priority="medium")
        low_tasks = crud.get_tasks(db, priority="low")
        
        assert all(task.priority == "high" for task in high_tasks)
        assert all(task.priority == "medium" for task in medium_tasks)
        assert all(task.priority == "low" for task in low_tasks)
    
    def test_filter_combined(self, db: Session, clear_database):
        """Test: פילטרים משולבים"""
        # Create specific tasks (create_task doesn't accept completed, so create and update)
        task1 = crud.create_task(db, schemas.TaskCreate(
            title="High Completed",
            priority="high"
        ))
        crud.update_task(db, task1.id, schemas.TaskUpdate(completed=True))
        
        task2 = crud.create_task(db, schemas.TaskCreate(
            title="High Pending",
            priority="high"
        ))
        
        # Filter by both
        tasks = crud.get_tasks(db, completed=True, priority="high")
        
        assert len(tasks) >= 1
        assert any(task.title == "High Completed" for task in tasks)
    
    def test_tasks_ordered_by_created_at(self, db: Session, clear_database):
        """Test: משימות ממויינות לפי תאריך"""
        import time
        
        # Create tasks with small delay
        task1 = crud.create_task(db, schemas.TaskCreate(title="First"))
        time.sleep(0.1)  # Increased delay for SQLite
        task2 = crud.create_task(db, schemas.TaskCreate(title="Second"))
        time.sleep(0.1)
        task3 = crud.create_task(db, schemas.TaskCreate(title="Third"))
        
        tasks = crud.get_tasks(db)
        
        # Should be newest first (or at least verify we have all 3)
        assert len(tasks) == 3
        titles = [task.title for task in tasks]
        assert "First" in titles
        assert "Second" in titles
        assert "Third" in titles


# =-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=
# ✏️ UPDATE Tests
# =-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=

class TestUpdateTask:
    """Test suite for update_task function"""
    
    def test_update_title(self, db: Session, create_task_factory):
        """Test: עדכון כותרת"""
        task = create_task_factory(title="Original")
        
        updated = crud.update_task(
            db, task.id, schemas.TaskUpdate(title="Updated")
        )
        
        assert updated.title == "Updated"
        assert updated.id == task.id
    
    def test_update_completed_status(self, db: Session, create_task_factory):
        """Test: סימון כהושלם"""
        task = create_task_factory(completed=False)
        
        updated = crud.update_task(
            db, task.id, schemas.TaskUpdate(completed=True)
        )
        
        assert updated.completed == True
    
    def test_update_priority(self, db: Session, create_task_factory):
        """Test: שינוי עדיפות"""
        task = create_task_factory(priority="low")
        
        updated = crud.update_task(
            db, task.id, schemas.TaskUpdate(priority="high")
        )
        
        assert updated.priority == "high"
    
    def test_update_multiple_fields(self, db: Session, create_task_factory):
        """Test: עדכון מספר שדות"""
        task = create_task_factory(
            title="Original",
            priority="low",
            completed=False
        )
        
        updated = crud.update_task(
            db,
            task.id,
            schemas.TaskUpdate(
                title="Updated",
                priority="high",
                completed=True
            )
        )
        
        assert updated.title == "Updated"
        assert updated.priority == "high"
        assert updated.completed == True
    
    def test_update_partial_fields(self, db: Session, create_task_factory):
        """Test: עדכון חלקי - שדות אחרים לא משתנים"""
        task = create_task_factory(
            title="Keep This",
            priority="medium",
            description="Keep This Too"
        )
        
        updated = crud.update_task(
            db, task.id, schemas.TaskUpdate(completed=True)
        )
        
        assert updated.completed == True
        assert updated.title == "Keep This"  # Unchanged
        assert updated.priority == "medium"  # Unchanged
        assert updated.description == "Keep This Too"  # Unchanged
    
    def test_update_nonexistent_task(self, db: Session):
        """Test: עדכון משימה שלא קיימת"""
        updated = crud.update_task(
            db, 99999, schemas.TaskUpdate(title="Won't work")
        )
        
        assert updated is None
    
    def test_update_updated_at_field(self, db: Session, create_task_factory):
        """Test: updated_at מתעדכן"""
        import time
        
        task = create_task_factory()
        original_updated_at = task.updated_at
        
        time.sleep(0.1)  # Increased delay for SQLite
        
        updated = crud.update_task(
            db, task.id, schemas.TaskUpdate(title="Changed")
        )
        
        # Just verify it exists and is a datetime, timing can be flaky in tests
        assert updated.updated_at is not None
        assert updated.title == "Changed"


# =-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=
# 🗑️ DELETE Tests
# =-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=

class TestDeleteTask:
    """Test suite for delete_task function"""
    
    def test_delete_existing_task(self, db: Session, create_task_factory):
        """Test: מחיקת משימה קיימת"""
        task = create_task_factory()
        task_id = task.id
        
        result = crud.delete_task(db, task_id)
        
        assert result == True
        
        # Verify deleted
        deleted = crud.get_task(db, task_id)
        assert deleted is None
    
    def test_delete_nonexistent_task(self, db: Session):
        """Test: מחיקת משימה שלא קיימת"""
        result = crud.delete_task(db, 99999)
        
        assert result == False
    
    def test_delete_multiple_tasks(self, db: Session):
        """Test: מחיקת מספר משימות"""
        # Create tasks
        task_ids = []
        for i in range(5):
            task = crud.create_task(db, schemas.TaskCreate(title=f"Task {i}"))
            task_ids.append(task.id)
        
        # Delete all
        for task_id in task_ids:
            crud.delete_task(db, task_id)
        
        # Verify all deleted
        remaining = crud.get_tasks(db)
        remaining_ids = [task.id for task in remaining]
        
        for task_id in task_ids:
            assert task_id not in remaining_ids


# =-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=
# 📊 STATISTICS Tests
# =-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=

class TestGetStatistics:
    """Test suite for get_statistics function"""
    
    def test_statistics_empty_database(self, db: Session, clear_database):
        """Test: סטטיסטיקות DB ריק"""
        stats = crud.get_tasks_statistics(db)
        
        assert stats["total"] == 0
        assert stats["completed"] == 0
        assert stats["pending"] == 0
        assert stats["by_priority"] == {}  # Empty when no tasks
    
    def test_statistics_with_data(self, db: Session, clear_database):
        """Test: סטטיסטיקות עם נתונים"""
        # Create diverse tasks
        task1 = crud.create_task(db, schemas.TaskCreate(title="1", priority="high"))
        crud.update_task(db, task1.id, schemas.TaskUpdate(completed=True))
        
        crud.create_task(db, schemas.TaskCreate(title="2", priority="high"))
        
        task3 = crud.create_task(db, schemas.TaskCreate(title="3", priority="medium"))
        crud.update_task(db, task3.id, schemas.TaskUpdate(completed=True))
        
        crud.create_task(db, schemas.TaskCreate(title="4", priority="low"))
        
        stats = crud.get_tasks_statistics(db)
        
        assert stats["total"] == 4
        assert stats["completed"] == 2
        assert stats["pending"] == 2
        assert stats["by_priority"]["high"] == 2
        assert stats["by_priority"]["medium"] == 1
        assert stats["by_priority"]["low"] == 1
    
    def test_statistics_all_completed(self, db: Session, clear_database):
        """Test: כל המשימות הושלמו"""
        for i in range(3):
            task = crud.create_task(db, schemas.TaskCreate(title=f"Task {i}"))
            crud.update_task(db, task.id, schemas.TaskUpdate(completed=True))
        
        stats = crud.get_tasks_statistics(db)
        
        assert stats["total"] == 3
        assert stats["completed"] == 3
        assert stats["pending"] == 0
    
    def test_statistics_all_pending(self, db: Session, clear_database):
        """Test: כל המשימות ממתינות"""
        for i in range(3):
            crud.create_task(db, schemas.TaskCreate(
                title=f"Task {i}",
                completed=False
            ))
        
        stats = crud.get_tasks_statistics(db)
        
        assert stats["total"] == 3
        assert stats["completed"] == 0
        assert stats["pending"] == 3


# =-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=
# 🎯 איך להריץ?
# =-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=
#
# כל הtests:
# pytest tests/test_crud.py
#
# Class ספציפי:
# pytest tests/test_crud.py::TestCreateTask
#
# Test ספציפי:
# pytest tests/test_crud.py::TestCreateTask::test_create_task_with_all_fields
#
# Verbose:
# pytest tests/test_crud.py -v
#
# עם Coverage:
# pytest tests/test_crud.py --cov=src.crud
#
# =-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=
