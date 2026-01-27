"""
conftest.py - Pytest Configuration & Shared Fixtures

🎯 תפקיד: מגדיר fixtures משותפים לכל הtests

💡 למה conftest.py?
- Fixtures שחוזרים בכל test
- Setup ו-Teardown אוטומטיים
- קוד נקי ו-DRY (Don't Repeat Yourself)
"""

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from fastapi.testclient import TestClient

from src.main import app
from src.database import Base, get_db
from src.models import Task
from src import schemas

# =-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=
# 🗄️ Database Fixtures
# =-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=

@pytest.fixture(scope="session")
def engine():
    """
    Session-wide test database engine.
    
    scope="session" = יוצר פעם אחת לכל session של pytest
    """
    SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"
    engine = create_engine(
        SQLALCHEMY_DATABASE_URL,
        connect_args={"check_same_thread": False}
    )
    Base.metadata.create_all(bind=engine)
    yield engine
    Base.metadata.drop_all(bind=engine)


@pytest.fixture(scope="function")
def db(engine) -> Session:
    """
    Function-scoped database session.
    
    scope="function" = DB נקי בכל test!
    כל test מקבל DB ריק, בלי השפעות של tests אחרים
    """
    connection = engine.connect()
    transaction = connection.begin()
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=connection)
    session = SessionLocal()
    
    yield session
    
    session.close()
    transaction.rollback()
    connection.close()


@pytest.fixture(scope="function")
def client(db: Session):
    """
    TestClient with database override.
    
    מחליף את get_db האמיתי ב-DB של הבדיקות
    """
    def override_get_db():
        try:
            yield db
        finally:
            pass
    
    app.dependency_overrides[get_db] = override_get_db
    
    with TestClient(app) as test_client:
        yield test_client
    
    app.dependency_overrides.clear()


# =-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=
# 📝 Sample Data Fixtures
# =-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=

@pytest.fixture
def sample_task_data():
    """
    Sample task data for testing.
    """
    return {
        "title": "Test Task",
        "description": "This is a test task",
        "priority": "medium"
    }


@pytest.fixture
def sample_tasks(db: Session):
    """
    Create sample tasks in the database.
    
    Returns: List[Task]
    """
    tasks = [
        Task(
            title="High Priority Task",
            description="This is important",
            priority="high",
            completed=False
        ),
        Task(
            title="Completed Task",
            description="This is done",
            priority="medium",
            completed=True
        ),
        Task(
            title="Low Priority Task",
            description="Can wait",
            priority="low",
            completed=False
        ),
    ]
    
    for task in tasks:
        db.add(task)
    db.commit()
    
    for task in tasks:
        db.refresh(task)
    
    return tasks


@pytest.fixture
def create_task_factory(db: Session):
    """
    Factory fixture for creating tasks.
    
    Usage:
        task = create_task_factory(title="My Task", priority="high")
    """
    def _create_task(**kwargs):
        task_data = {
            "title": kwargs.get("title", "Test Task"),
            "description": kwargs.get("description", "Test Description"),
            "priority": kwargs.get("priority", "medium"),
            "completed": kwargs.get("completed", False),
        }
        task = Task(**task_data)
        db.add(task)
        db.commit()
        db.refresh(task)
        return task
    
    return _create_task


# =-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=
# 🎯 Utility Fixtures
# =-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=

@pytest.fixture
def clear_database(db: Session):
    """
    Clear all data from database.
    
    Usage:
        def test_something(clear_database):
            # DB is now empty
    """
    db.query(Task).delete()
    db.commit()


# =-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=
# 📊 Test Configuration
# =-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=

def pytest_configure(config):
    """
    Configure pytest with custom markers.
    """
    config.addinivalue_line(
        "markers", "slow: marks tests as slow (deselect with '-m \"not slow\"')"
    )
    config.addinivalue_line(
        "markers", "integration: marks tests as integration tests"
    )
    config.addinivalue_line(
        "markers", "unit: marks tests as unit tests"
    )


# =-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=
# 💡 איך להשתמש ב-fixtures?
# =-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=
#
# Example Test:
#
# def test_create_task(db, sample_task_data):
#     """db ו-sample_task_data יועברו אוטומטית!"""
#     from src.crud import create_task
#     task = create_task(db, schemas.TaskCreate(**sample_task_data))
#     assert task.title == sample_task_data["title"]
#
# =-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=
