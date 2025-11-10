
import pytest
from backend.app import create_app
from backend.routes import user,cycle,symptom,reminder,notifications

@pytest.fixture
def client():
    app = create_app()
    app.config.update({
        "TESTING": True})
    return app.test_client()
def test_user_route(client):
    response = client.get('/api/users')
    assert response.status_code in (200, 401, 404)
def test_cycle_route(client):
    response = client.get('/api/cycles')
    assert response.status_code in (200, 401, 404)
def test_symptom_route(client):
    response = client.get('/api/symptoms')
    assert response.status_code in (200, 401, 404)
def test_reminder_route(client):
    response = client.get('/api/reminders/medications')
    assert response.status_code in (200, 401, 404)
def test_notifications_route(client):
    response = client.get('/api/notifications/all')
    assert response.status_code in (200, 401, 404)