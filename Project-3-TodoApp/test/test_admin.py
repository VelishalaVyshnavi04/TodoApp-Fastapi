from .utils import override_get_current_user,override_get_db,TestingSessionLocal,client,test_todo
from routers.admin import get_db,get_current_user
from fastapi import status
from models import Todos
from main import app

app.dependency_overrides[get_db]=override_get_db
app.dependency_overrides[get_current_user]=override_get_current_user


def test_admin_read_all_authenticated(test_todo):

    response=client.get('/admin/todo')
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


def test_admin_delete_todo(test_todo):

    response=client.delete('/admin/todo/1')
    assert response.status_code==status.HTTP_204_NO_CONTENT
    db=TestingSessionLocal()
    Model=db.query(Todos).filter(Todos.id==1).first()
    assert Model is None

def test_admin_delete_todo_not_found():
    response=client.delete('/admin/todo/9999')
    assert response.status_code==status.HTTP_404_NOT_FOUND
    assert response.json()=={'detail':'Todo not found'}