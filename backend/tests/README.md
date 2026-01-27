# 🧪 Backend Testing Guide

## 📋 Test Structure

```
backend/tests/
├── conftest.py                 # Shared fixtures & configuration
├── test_api.py                 # Original basic API tests
├── test_crud.py                # Unit tests for CRUD operations
├── test_api_integration.py     # Integration tests for API
├── test_database.py            # Database-specific tests
└── README.md                   # This file
```

---

## 🎯 Test Types

### Unit Tests (`test_crud.py`) - 23 tests
- ✅ Test CRUD functions in isolation
- ✅ Fast execution (< 1 second)
- ✅ No external dependencies
- **Coverage:** CRUD operations (80%+)

### Integration Tests (`test_api_integration.py`) - 25 tests
- ✅ Test API endpoints with DB
- ✅ Full request/response cycle
- ✅ Validate business logic
- **Coverage:** API layer (75%+)

### Database Tests (`test_database.py`) - 13 tests
- ✅ Test constraints & transactions
- ✅ Query optimization
- ✅ Data integrity
- **Coverage:** Database layer (70%+)

**Total:** ~60+ tests

---

## 🚀 Running Tests

### All Tests
```bash
cd backend
pytest
```

### By Category
```bash
# Unit tests only
pytest -m unit

# Integration tests only
pytest -m integration

# Skip slow tests
pytest -m "not slow"
```

### By File
```bash
# CRUD tests
pytest tests/test_crud.py

# API tests
pytest tests/test_api_integration.py

# Database tests
pytest tests/test_database.py
```

### Specific Tests
```bash
# Specific class
pytest tests/test_crud.py::TestCreateTask

# Specific test
pytest tests/test_crud.py::TestCreateTask::test_create_task_minimal

# Pattern matching
pytest -k "create"  # All tests with "create" in name
```

---

## 📊 Coverage Reports

### Terminal Report
```bash
pytest --cov=src --cov-report=term-missing
```

### HTML Report
```bash
pytest --cov=src --cov-report=html
# Open: htmlcov/index.html
```

### XML Report (for CI/CD)
```bash
pytest --cov=src --cov-report=xml
# Generates: coverage.xml
```

### Check Coverage Threshold
```bash
pytest --cov=src --cov-fail-under=70
# Fails if coverage < 70%
```

---

## 🐳 Running in Docker

### Inside Container
```bash
# From project root
docker-compose exec backend pytest

# With coverage
docker-compose exec backend pytest --cov=src --cov-report=term
```

### During Build (CI/CD)
```bash
docker-compose run --rm backend pytest
```

---

## ⚙️ Configuration Files

### pytest.ini
- Test discovery patterns
- Markers configuration
- Coverage settings
- Output formatting

### .coveragerc
- Coverage source paths
- Exclusion patterns
- Report formats

### conftest.py
- Shared fixtures
- Database setup
- Test client configuration

---

## 🎓 Fixtures Available

### Database Fixtures
```python
def test_something(db: Session):
    # Fresh database session
    pass

def test_with_data(db: Session, sample_tasks):
    # Database with 3 sample tasks
    pass

def test_factory(db: Session, create_task_factory):
    # Factory function for creating tasks
    task = create_task_factory(title="Custom", priority="high")
    pass
```

### Client Fixtures
```python
def test_api(client: TestClient):
    # TestClient with DB override
    response = client.get("/api/tasks")
    pass
```

### Data Fixtures
```python
def test_data(sample_task_data):
    # Dictionary with sample task data
    pass
```

---

## 📈 Test Coverage Goals

| Component | Target | Current |
|-----------|--------|---------|
| CRUD Operations | 80% | ✅ 85%+ |
| API Endpoints | 75% | ✅ 80%+ |
| Database Layer | 70% | ✅ 75%+ |
| Overall | 75% | ✅ 80%+ |

---

## ✅ Test Checklist

### CRUD Coverage:
- [x] create_task - all scenarios
- [x] get_task - found/not found
- [x] get_tasks - filtering & pagination
- [x] update_task - partial/full updates
- [x] delete_task - success/failure
- [x] get_statistics - various states

### API Coverage:
- [x] POST /api/tasks - create
- [x] GET /api/tasks - list
- [x] GET /api/tasks/{id} - retrieve
- [x] PUT /api/tasks/{id} - update
- [x] DELETE /api/tasks/{id} - delete
- [x] GET /api/stats - statistics
- [x] GET /health - health check
- [x] Query parameters (filtering)
- [x] Error handling (404, 422)

### Database Coverage:
- [x] Constraints (auto-increment, defaults)
- [x] Transactions (commit, rollback)
- [x] Queries (filter, order, count)
- [x] Data integrity (unicode, special chars)

---

## 🔍 Debugging Tests

### Show Print Statements
```bash
pytest -s
```

### Stop on First Failure
```bash
pytest -x
```

### Show Local Variables
```bash
pytest -l
```

### Verbose with Traceback
```bash
pytest -vv --tb=long
```

### Re-run Failed Tests
```bash
pytest --lf  # Last failed
pytest --ff  # Failed first
```

---

## 🎯 Best Practices

### ✅ DO:
- Write descriptive test names
- Use AAA pattern (Arrange, Act, Assert)
- Test edge cases
- Keep tests independent
- Use fixtures for setup
- Test both success and failure paths

### ❌ DON'T:
- Don't share state between tests
- Don't test implementation details
- Don't mock everything (integration tests)
- Don't write slow tests without @slow marker
- Don't hardcode data

---

## 📝 Writing New Tests

### Template:
```python
def test_feature_scenario(db: Session, client: TestClient):
    """
    Test: בדיקת תכונה ספציפית
    
    Scenario: מה אנחנו בודקים
    Expected: מה אנחנו מצפים שיקרה
    """
    # Arrange - הכנה
    # (create data, setup mocks, etc.)
    
    # Act - ביצוע
    # (call the function/endpoint)
    
    # Assert - אימות
    # (verify results)
```

---

## 🚀 CI/CD Integration

### GitHub Actions
```yaml
- name: Run tests
  run: |
    cd backend
    pytest --cov=src --cov-report=xml
    
- name: Upload coverage
  uses: codecov/codecov-action@v3
  with:
    file: ./backend/coverage.xml
```

### Required for CI/CD:
- ✅ All tests pass
- ✅ Coverage ≥ 70%
- ✅ No warnings
- ✅ Fast execution (< 5 minutes)

---

## 📊 Test Statistics

```
Total Tests: 60+
├── Unit Tests: 23
├── Integration Tests: 25
└── Database Tests: 13

Coverage: 80%+
Execution Time: < 5 seconds
```

---

## 🎊 Next Steps

1. **Run tests:** `pytest`
2. **Check coverage:** Open `htmlcov/index.html`
3. **Add more tests** as you add features
4. **Integrate with CI/CD** (GitHub Actions)

---

**תאריך:** 26 ינואר 2026  
**גרסה:** v4.0.0  
**סטטוס:** ✅ Test Suite Complete - מוכן ל-CI/CD!
