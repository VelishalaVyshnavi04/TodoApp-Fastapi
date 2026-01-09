from fastapi import APIRouter,Depends, HTTPException,Path,status
from models import Todos, Users
from database import sessionLocal
from typing import Annotated
from sqlalchemy.orm import Session 
from pydantic import BaseModel,Field
from routers.auth import get_current_user,bcrypt_context

router=APIRouter(
    prefix='/user',
    tags=['user']
)


def get_db():
    db=sessionLocal() #import sessionLocal from database.py file
    try:
        yield db
    finally:
        db.close()

""" the yield means only the code prior to and including the yield statement is executed before sending
a response.The code following the yield statement is executed after the response has been delivered."""

db_dependency=Annotated[Session,Depends(get_db)]
#here Annotated is from typing , Session from sqlalchemy.orm and depends is from fastapi
#here Depends is a dependency injection system provided by FastAPI which allows us to define dependencies for our path operation functions
#Dependency injections means that we need to do something before we execute the main logic 
#with depends we are injecting some dependency that our function relies on here db opening up and creating session with which we get our information and then closing it
#to create dependency injection we need to use Annotated

user_dependency=Annotated[dict,Depends(get_current_user)]

class UserVerification(BaseModel):
    password: str 
    new_password: str=Field(min_length=6)



@router.get('/',status_code=status.HTTP_200_OK)
async def get_user(user:user_dependency,db:db_dependency):
    if user is None:
        raise HTTPException(status_code=401,
                                detail='Authentication Failed')
    
    return db.query(Users).filter(Users.id==user.get('id')).first()


#we will ask user to enter the current password and the new password , we will verify the current password and if its correct we will update the password to new password

@router.put('/password',status_code=status.HTTP_204_NO_CONTENT)
async def change_password(user:user_dependency, db:db_dependency, user_verification: UserVerification):
    
    if user is None:
        raise HTTPException(status_code=401,
                                detail='Authentication Failed')
    
    if user_verification.password is None or user_verification.new_password is None:
        raise HTTPException(status_code=400,
                            detail='Password and new password are required')
    
    
    user_model=db.query(Users).filter(Users.id==user.get('id')).first()

    if user_model is None:
        raise HTTPException(status_code=404,
                            detail='User not found')

    if not bcrypt_context.verify(user_verification.password,user_model.hashed_password):
        raise HTTPException(status_code=401,
                            detail='Erron on password change')

    new_hashed_password = bcrypt_context.hash(user_verification.new_password)
    
    user_model.hashed_password=new_hashed_password

    
    db.add(user_model)
    db.commit()

@router.put('/phonenumber/{phone_number}',status_code=status.HTTP_204_NO_CONTENT)
async def change_phone_number(user:user_dependency, db:db_dependency,phone_number: str):

    if user is None:
        raise HTTPException(status_code=401,
                                detail='Authentication Failed')
    
    user_model=db.query(Users).filter(Users.id==user.get('id')).first()

    if user_model is None:
             raise HTTPException(status_code=404,
                            detail='User not found')
    
    user_model.phonenumber=phone_number

    db.add(user_model)
    db.commit()

