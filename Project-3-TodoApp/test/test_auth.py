from .utils import override_get_db,TestingSessionLocal,client,test_user
from routers.auth import get_db,authenticate_user,create_access_token,SECRET_KEY,ALGORITHM,get_current_user
from fastapi import status
from models import Users
from main import app
from jose import jwt 
from datetime import datetime,timedelta
import pytest
from fastapi import HTTPException

app.dependency_overrides[get_db]=override_get_db

def test_authenticate_user_success(test_user):
    db=TestingSessionLocal()
    authenticated_user=authenticate_user(test_user.username,'test1234',db)
    assert authenticated_user is not None
    assert authenticated_user.username==test_user.username

    non_existent_user=authenticate_user('wrongusername','test1234',db)
    assert non_existent_user is False

    wrong_password_user=authenticate_user(test_user.username,'wrongpassword',db)
    assert wrong_password_user is False

def test_create_access_token():
    username='testuser'
    user_id=1
    role='user'
    expires_delta=timedelta(minutes=30)

    token=create_access_token(username,user_id,role,expires_delta)

    decoded_token=jwt.decode(token,SECRET_KEY,algorithms=[ALGORITHM],options={"verify_signature":False})

    assert decoded_token['sub']==username
    assert decoded_token['id']==user_id
    assert decoded_token['role']==role

#pytest by default cannot test asynchronous functionality 
#to enable testing asynchronous functions we need to install pytest-asyncio package
#after installing import pytest and mark this function using decorator @pytest.mark.asyncio

@pytest.mark.asyncio
async def test_get_current_user_valid_token():
       
       encode={
            'sub':'testuser',
            'id':1,
            'role':'user',
       }

       token=jwt.encode(encode,SECRET_KEY,algorithm=ALGORITHM)

       user=await get_current_user(token)  #since get_current_user is an async function we need to use await here

       assert user=={
           'username':'testuser', 'id': 1,'user_role': 'user'
        }


@pytest.mark.asyncio
async def test_get_current_user_missing_payload():
     encode={'role':'user'}
     token=jwt.encode(encode,SECRET_KEY,algorithm=ALGORITHM)

     with pytest.raises(HTTPException) as exc_info:
            await get_current_user(token)
      #here what we are saying is when we are testing if exception is raised we want to capture that exception as exc_info variable
     assert exc_info.value.status_code==status.HTTP_401_UNAUTHORIZED
     assert exc_info.value.detail=='could not validate user.'