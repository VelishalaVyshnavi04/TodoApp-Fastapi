from main import app
from routers.todos import get_db,get_current_user
from fastapi import status
from models import Todos
from .utils import override_get_current_user,override_get_db,TestingSessionLocal,client,test_todo


"""
Now to be able to actually use this override get db, we need to use a app dependency override.
We need to say hey, when we're running a test and we use this dependency injection, we need to override the get_db call which is right here(main.py).
We need to override this get_db call to instead call our override_get_db.And that's because our db is pointing to our session that's testing and not our production database.
"""

app.dependency_overrides[get_db]=override_get_db
#whenever user dependency is called we are going to create a mock and fake the user authentication for testing purpose
#this way we dont have to actually login each time we run the test cases
app.dependency_overrides[get_current_user]=override_get_current_user



def test_read_all_authenticated(test_todo):
    response=client.get('/todos')
    assert response.status_code==status.HTTP_200_OK
    assert response.json()==[
        {
            'id':1,
            'title':"Learn to code",
            'description':"Need to learn everyday",
            'priority':5,
            'completed':False,
            'owner_id':1
        }
    ]


def test_read_one_authenticated(test_todo):
    response=client.get('/todos/todo/1')
    assert response.status_code==status.HTTP_200_OK
    assert response.json()=={
            'id':1,
            'title':"Learn to code",
            'description':"Need to learn everyday",
            'priority':5,
            'completed':False,
            'owner_id':1
        }
    

def test_read_one_authenticated_not_found(test_todo):
    response=client.get('/todos/todo/2')
    assert response.status_code==status.HTTP_404_NOT_FOUND
    assert response.json()=={'detail':'Todo not found'}
    

def test_create_todo(test_todo):
    request_data={
        'title':'New Todo!',
        'description':'New Todo description',
        'priority':5,
        'completed':False
    }
    
    response=client.post('/todos/todo',json=request_data)
    assert response.status_code==status.HTTP_201_CREATED
    
    db=TestingSessionLocal()
    todo_model=db.query(Todos).filter(Todos.id==2).first()
    assert todo_model.title==request_data['title']
    assert todo_model.description==request_data['description']
    assert todo_model.priority==request_data['priority']
    assert todo_model.completed==request_data['completed']


def test_update_todo(test_todo):
    request_data={
        'title':'Updated Todo',
        'description':'Updated description',
        'priority':3,
        'completed':True
    }

    response=client.put('/todos/todo/1',json=request_data)

    assert response.status_code==status.HTTP_204_NO_CONTENT

    db=TestingSessionLocal()
    todo_model=db.query(Todos).filter(Todos.id==1).first()
    assert todo_model.title==request_data['title']
    assert todo_model.description==request_data['description']
    assert todo_model.priority==request_data['priority']
    assert todo_model.completed==request_data['completed']


def test_update_todo_not_found(test_todo):
    request_data={
        'title':'Updated Todo',
        'description':'Updated description',
        'priority':3,
        'completed':True
    }
    response=client.put('/todos/todo/3',json=request_data)
    assert response.status_code==status.HTTP_404_NOT_FOUND
    assert response.json()=={'detail':'Todo not found'}

def test_delete_todo(test_todo):
   response=client.delete('/todos/todo/1')
   assert response.status_code==status.HTTP_204_NO_CONTENT
   db=TestingSessionLocal()
   Model=db.query(Todos).filter(Todos.id==1).first()
   assert Model is None #because we have deleted the todo with id 1


def test_delete_todo_not_found():
    response=client.delete('/todos/todo/5')
    assert response.status_code==status.HTTP_404_NOT_FOUND
    assert response.json()=={'detail':'Todo not found'}