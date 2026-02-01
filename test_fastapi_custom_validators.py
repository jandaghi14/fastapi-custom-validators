from fastapi.testclient import TestClient
from fastapi_custom_validators import app, todos
import fastapi_custom_validators

client= TestClient(app)


def setup_function():
    todos.clear()
    fastapi_custom_validators.next_id=1
    

def test_create_valid_todo():
    setup_function()
    response= client.post('/todos', json={'title': 'Buy Milk', 'description':'Test desc', 'priority': 3})
    assert response.status_code== 201
    assert response.json()['title'] == 'Buy Milk'
    
    

def test_title_too_short():
    setup_function()
    response= client.post('/todos', json={'title': '', 'description':'Test desc', 'priority': 3})
    assert response.status_code== 422
    assert response.json()['detail'][0]['msg'] == 'String should have at least 1 character'


def test_title_whitespace_only():
    setup_function()
    response= client.post('/todos', json={'title': '   ', 'description':'Test desc', 'priority': 3})
    assert response.status_code== 422
    assert response.json()['detail'][0]['msg'] == 'Value error, Title cannot be only whitespace'




def test_priority_too_high():
    setup_function()
    response= client.post('/todos', json={'title': 'Buy Milk', 'description':'Test desc', 'priority': 7})
    assert response.status_code== 422
    assert response.json()['detail'][0]['msg'] == 'Input should be less than or equal to 5'


def test_urgent_without_description():
    setup_function()
    response= client.post('/todos', json={'title': 'Buy Milk', 'description':'', 'priority': 5})
    assert response.status_code== 422
    assert response.json()['detail'][0]['msg'] == 'Value error, Urgent todos must have a description'




def test_description_whitespace_becomes_none():
    setup_function()
    response= client.post('/todos', json={'title': 'Buy Milk', 'description':'     ', 'priority': 3})
    assert response.status_code== 201
    assert response.json()['description'] == None

def test_title_gets_trimmed():
    setup_function()
    response = client.post('/todos', json={'title': '  Buy Milk  ', 'priority': 3})
    assert response.status_code == 201
    assert response.json()['title'] == 'Buy Milk'  # Trimmed!

def test_get_todo_by_id():
    setup_function()
    create_response = client.post('/todos', json={'title': 'Test', 'priority': 3})
    todo_id = create_response.json()['id']
    
    get_response = client.get(f'/todos/{todo_id}')
    assert get_response.status_code == 200
    assert get_response.json()['title'] == 'Test'

def test_get_nonexistent_todo():
    setup_function()
    response = client.get('/todos/999')
    assert response.status_code == 404
    assert 'not found' in response.json()['detail'].lower()