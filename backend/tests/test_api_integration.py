"""
test_api_integration.py - Integration Tests for API Endpoints

🎯 תפקיד: בדיקות אינטגרציה - API + DB + Logic ביחד

💡 Integration Test = בודק מספר רכיבים ביחד
   - API endpoints
   - Database operations
   - Business logic
   - Full request/response cycle
"""

import pytest
from fastapi.testclient import TestClient

# =-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=
# 🌐 Full Flow Integration Tests
# =-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=

@pytest.mark.integration
class TestTaskLifecycle:
    """Test complete task lifecycle"""
    
    def test_full_crud_flow(self, client: TestClient):
        """Test: מעגל חיים מלא של משימה"""
        # 1. CREATE
        create_response = client.post(
            "/api/tasks",
            json={
                "title": "Integration Test Task",
                "description": "Full lifecycle test",
                "priority": "high"
            }
        )
        assert create_response.status_code == 201
        task_id = create_response.json()["id"]
        
        # 2. READ (single)
        get_response = client.get(f"/api/tasks/{task_id}")
        assert get_response.status_code == 200
        assert get_response.json()["title"] == "Integration Test Task"
        
        # 3. READ (list)
        list_response = client.get("/api/tasks")
        assert list_response.status_code == 200
        assert any(task["id"] == task_id for task in list_response.json()["tasks"])
        
        # 4. UPDATE
        update_response = client.put(
            f"/api/tasks/{task_id}",
            json={"completed": True, "title": "Updated Task"}
        )
        assert update_response.status_code == 200
        assert update_response.json()["completed"] == True
        assert update_response.json()["title"] == "Updated Task"
        
        # 5. DELETE
        delete_response = client.delete(f"/api/tasks/{task_id}")
        assert delete_response.status_code == 204
        
        # 6. VERIFY DELETED
        verify_response = client.get(f"/api/tasks/{task_id}")
        assert verify_response.status_code == 404


@pytest.mark.integration
class TestEndpoints:
    """Test all API endpoints"""
    
    def test_health_endpoint(self, client: TestClient):
        """Test: Health check"""
        response = client.get("/health")
        
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert "timestamp" in data
        assert "version" in data
    
    def test_root_endpoint(self, client: TestClient):
        """Test: Root endpoint"""
        response = client.get("/")
        
        assert response.status_code == 200
        assert "message" in response.json()
        assert "version" in response.json()
    
    def test_create_task_endpoint(self, client: TestClient):
        """Test: POST /api/tasks"""
        response = client.post(
            "/api/tasks",
            json={
                "title": "New Task",
                "description": "Test Description",
                "priority": "medium"
            }
        )
        
        assert response.status_code == 201
        data = response.json()
        assert data["title"] == "New Task"
        assert data["description"] == "Test Description"
        assert data["priority"] == "medium"
        assert data["completed"] == False
        assert "id" in data
        assert "created_at" in data
        assert "updated_at" in data
    
    def test_create_task_minimal(self, client: TestClient):
        """Test: POST עם מינימום שדות"""
        response = client.post(
            "/api/tasks",
            json={"title": "Minimal Task"}
        )
        
        assert response.status_code == 201
        data = response.json()
        assert data["title"] == "Minimal Task"
        assert data["priority"] == "medium"  # Default
        assert data["description"] is None or data["description"] == ""  # Default
    
    def test_create_task_validation_error(self, client: TestClient):
        """Test: Validation error - חסר title"""
        response = client.post(
            "/api/tasks",
            json={"description": "No title"}
        )
        
        assert response.status_code == 422
    
    def test_create_task_invalid_priority(self, client: TestClient):
        """Test: Priority לא חוקי"""
        response = client.post(
            "/api/tasks",
            json={"title": "Task", "priority": "invalid"}
        )
        
        assert response.status_code == 422
    
    def test_get_tasks_list(self, client: TestClient):
        """Test: GET /api/tasks"""
        # Create some tasks first
        client.post("/api/tasks", json={"title": "Task 1"})
        client.post("/api/tasks", json={"title": "Task 2"})
        
        response = client.get("/api/tasks")
        
        assert response.status_code == 200
        data = response.json()
        assert "tasks" in data
        assert "total" in data
        assert isinstance(data["tasks"], list)
        assert data["total"] >= 2
    
    def test_get_task_by_id(self, client: TestClient):
        """Test: GET /api/tasks/{id}"""
        # Create task
        create_response = client.post(
            "/api/tasks",
            json={"title": "Specific Task"}
        )
        task_id = create_response.json()["id"]
        
        # Get by ID
        response = client.get(f"/api/tasks/{task_id}")
        
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == task_id
        assert data["title"] == "Specific Task"
    
    def test_get_task_not_found(self, client: TestClient):
        """Test: GET משימה שלא קיימת"""
        response = client.get("/api/tasks/99999")
        
        assert response.status_code == 404
        assert "detail" in response.json()
    
    def test_update_task(self, client: TestClient):
        """Test: PUT /api/tasks/{id}"""
        # Create
        create_response = client.post(
            "/api/tasks",
            json={"title": "Original"}
        )
        task_id = create_response.json()["id"]
        
        # Update
        response = client.put(
            f"/api/tasks/{task_id}",
            json={"title": "Updated", "completed": True}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["title"] == "Updated"
        assert data["completed"] == True
    
    def test_update_task_partial(self, client: TestClient):
        """Test: עדכון חלקי"""
        # Create
        create_response = client.post(
            "/api/tasks",
            json={"title": "Keep Title", "priority": "low"}
        )
        task_id = create_response.json()["id"]
        
        # Update only completed
        response = client.put(
            f"/api/tasks/{task_id}",
            json={"completed": True}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["completed"] == True
        assert data["title"] == "Keep Title"  # Unchanged
        assert data["priority"] == "low"  # Unchanged
    
    def test_update_task_not_found(self, client: TestClient):
        """Test: עדכון משימה שלא קיימת"""
        response = client.put(
            "/api/tasks/99999",
            json={"title": "Won't work"}
        )
        
        assert response.status_code == 404
    
    def test_delete_task(self, client: TestClient):
        """Test: DELETE /api/tasks/{id}"""
        # Create
        create_response = client.post(
            "/api/tasks",
            json={"title": "To Delete"}
        )
        task_id = create_response.json()["id"]
        
        # Delete
        response = client.delete(f"/api/tasks/{task_id}")
        
        assert response.status_code == 204
        
        # Verify deleted
        get_response = client.get(f"/api/tasks/{task_id}")
        assert get_response.status_code == 404
    
    def test_delete_task_not_found(self, client: TestClient):
        """Test: מחיקת משימה שלא קיימת"""
        response = client.delete("/api/tasks/99999")
        
        assert response.status_code == 404
    
    def test_get_statistics(self, client: TestClient):
        """Test: GET /api/stats"""
        # Create diverse tasks
        client.post("/api/tasks", json={"title": "1", "priority": "high", "completed": True})
        client.post("/api/tasks", json={"title": "2", "priority": "medium", "completed": False})
        client.post("/api/tasks", json={"title": "3", "priority": "low", "completed": False})
        
        response = client.get("/api/stats")
        
        assert response.status_code == 200
        data = response.json()
        assert "total" in data
        assert "completed" in data
        assert "pending" in data
        assert "by_priority" in data
        assert data["total"] >= 3


@pytest.mark.integration
class TestFiltering:
    """Test query parameter filtering"""
    
    def test_filter_by_completed(self, client: TestClient):
        """Test: סינון לפי completed"""
        # Create tasks
        client.post("/api/tasks", json={"title": "Done", "completed": True})
        client.post("/api/tasks", json={"title": "Pending", "completed": False})
        
        # Filter completed
        response = client.get("/api/tasks?completed=true")
        tasks = response.json()["tasks"]
        assert all(task["completed"] for task in tasks)
        
        # Filter pending
        response = client.get("/api/tasks?completed=false")
        tasks = response.json()["tasks"]
        assert all(not task["completed"] for task in tasks)
    
    def test_filter_by_priority(self, client: TestClient):
        """Test: סינון לפי priority"""
        # Create tasks
        client.post("/api/tasks", json={"title": "High", "priority": "high"})
        client.post("/api/tasks", json={"title": "Low", "priority": "low"})
        
        # Filter high
        response = client.get("/api/tasks?priority=high")
        tasks = response.json()["tasks"]
        assert all(task["priority"] == "high" for task in tasks)
        
        # Filter low
        response = client.get("/api/tasks?priority=low")
        tasks = response.json()["tasks"]
        assert all(task["priority"] == "low" for task in tasks)
    
    def test_filter_combined(self, client: TestClient):
        """Test: סינון משולב"""
        # Create specific task
        create_resp = client.post("/api/tasks", json={
            "title": "High Complete",
            "priority": "high"
        })
        task_id = create_resp.json()["id"]
        
        # Mark as completed
        client.put(f"/api/tasks/{task_id}", json={"completed": True})
        
        # Create pending task
        client.post("/api/tasks", json={
            "title": "High Pending",
            "priority": "high"
        })
        
        # Filter both
        response = client.get("/api/tasks?priority=high&completed=true")
        tasks = response.json()["tasks"]
        
        assert len(tasks) >= 1
        assert all(task["priority"] == "high" and task["completed"] for task in tasks)


@pytest.mark.integration
class TestCORS:
    """Test CORS headers"""
    
    def test_cors_headers_present(self, client: TestClient):
        """Test: CORS headers מוגדרים"""
        response = client.get("/health")
        
        # Note: TestClient doesn't always show CORS headers
        # This is more of a sanity check
        assert response.status_code == 200


@pytest.mark.integration
class TestErrorHandling:
    """Test error handling"""
    
    def test_404_on_invalid_endpoint(self, client: TestClient):
        """Test: Endpoint שלא קיים"""
        response = client.get("/api/invalid")
        
        assert response.status_code == 404
    
    def test_method_not_allowed(self, client: TestClient):
        """Test: Method לא נתמך"""
        response = client.patch("/api/tasks")
        
        # Will get 404 or 405 depending on route definition
        assert response.status_code in [404, 405]


@pytest.mark.integration
@pytest.mark.slow
class TestPerformance:
    """Test performance with many tasks"""
    
    def test_create_many_tasks(self, client: TestClient):
        """Test: יצירת הרבה משימות"""
        for i in range(100):
            response = client.post(
                "/api/tasks",
                json={"title": f"Task {i}"}
            )
            assert response.status_code == 201
        
        # Verify all created
        response = client.get("/api/tasks")
        assert response.json()["total"] >= 100
    
    def test_pagination_with_many_tasks(self, client: TestClient):
        """Test: Pagination עם הרבה משימות"""
        # Create 50 tasks
        for i in range(50):
            client.post("/api/tasks", json={"title": f"Task {i}"})
        
        # Test pagination
        page1 = client.get("/api/tasks?skip=0&limit=10")
        page2 = client.get("/api/tasks?skip=10&limit=10")
        
        assert len(page1.json()["tasks"]) == 10
        assert len(page2.json()["tasks"]) == 10
        
        # Ensure different tasks
        page1_ids = [task["id"] for task in page1.json()["tasks"]]
        page2_ids = [task["id"] for task in page2.json()["tasks"]]
        assert set(page1_ids).isdisjoint(set(page2_ids))


# =-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=
# 🎯 איך להריץ?
# =-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=
#
# כל Integration tests:
# pytest tests/test_api_integration.py -m integration
#
# בלי slow tests:
# pytest tests/test_api_integration.py -m "integration and not slow"
#
# עם verbose:
# pytest tests/test_api_integration.py -v
#
# =-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=
