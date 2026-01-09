from fastapi import APIRouter,Depends, HTTPException,Path,status
from models import Todos #2 dots means 2 files outside the current file
from database import sessionLocal
from typing import Annotated
from sqlalchemy.orm import Session 
from pydantic import BaseModel,Field
from routers.auth import get_current_user

router=APIRouter(
    prefix='/admin',
    tags=['admin']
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


@router.get("/todo",status_code=status.HTTP_200_OK)
async def read_all(user:user_dependency,db:db_dependency):

    if user is None or user.get('user_role')!='admin':
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,
                                detail='Authentication Failed')
    
    return db.query(Todos).all()


@router.delete("/todo/{todo_id}",status_code=status.HTTP_204_NO_CONTENT)
async def delete_todo(user:user_dependency, db:db_dependency, todo_id:int=Path(gt=0)):

    if user is None or user.get('user_role')!='admin':
        raise HTTPException(status_code=401,detail='Authentication Failed')
    
    todo_model=db.query(Todos).filter(Todos.id==todo_id).first()

    if todo_model is None:
        raise HTTPException(status_code=404,
                            detail='Todo not found')
    
    db.query(Todos).filter(Todos.id==todo_id).delete()
    db.commit()
