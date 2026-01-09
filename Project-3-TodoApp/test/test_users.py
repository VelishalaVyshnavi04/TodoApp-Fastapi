from .utils import override_get_current_user,override_get_db,TestingSessionLocal,client,test_user
from routers.users import get_db,get_current_user
from fastapi import status
from models import Users
from main import app
from routers.auth import bcrypt_context
 

app.dependency_overrides[get_db]=override_get_db
app.dependency_overrides[get_current_user]=override_get_current_user

def test_return_user(test_user):
    response=client.get('/user/')
    assert response.status_code==status.HTTP_200_OK
    assert response.json()['username']=='codingwithrobytest'
    assert response.json()['email']=='codingwithroby@email.com'
    assert response.json()['first_name']=='Eric'
    assert response.json()['last_name']=='Roby'
    assert response.json()['role']=='admin'
    assert response.json()['phonenumber']=='1234567890'
    assert bcrypt_context.verify("test1234", response.json().get('hashed_password'))

""" Bcrypt adds a random "salt" every time you hash a password. This means hashing "test1234" twice gives you two different hashes, even though the password is the same:
    Key takeaway: Bcrypt's random salt makes each hash unique, so you can't compare hashes directly. Use bcrypt_context.verify(plain_password, hashed_password) to check if a password matches a hash.
"""

def test_change_password_success(test_user):

    request_data={
        'password':'test1234',
        'new_password':'newtest1234'
    }

    response=client.put('/user/password',json=request_data)

    assert response.status_code==status.HTTP_204_NO_CONTENT

    #verify that the password has been changed in the database
    db=TestingSessionLocal()
    user_model=db.query(Users).filter(Users.id==test_user.id).first()

    assert bcrypt_context.verify('newtest1234',user_model.hashed_password)


def test_change_password_invalid_current_password(test_user):
    request_data={
        'password':'test12345',
        'new_password':'newtest1234'
    }

    response=client.put('/user/password',json=request_data)
    
    assert response.status_code==status.HTTP_401_UNAUTHORIZED
    assert response.json()=={'detail':'Erron on password change'}


def test_change_phone_number_success(test_user):

    response=client.put('/user/phonenumber/0987654321')
    assert response.status_code==status.HTTP_204_NO_CONTENT
    #verify that the phone number has been changed in the database
    db=TestingSessionLocal()
    user_model=db.query(Users).filter(Users.id==test_user.id).first()
    assert user_model.phonenumber=='0987654321'