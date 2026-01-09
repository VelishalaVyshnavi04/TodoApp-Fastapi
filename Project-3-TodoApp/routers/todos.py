from fastapi import APIRouter,Depends, HTTPException,Path,status,Request
from models import Todos
from database import sessionLocal
from typing import Annotated
from sqlalchemy.orm import Session 
from pydantic import BaseModel,Field
from routers.auth import get_current_user, get_current_user_from_token
from starlette.responses import RedirectResponse
from fastapi.templating import Jinja2Templates


router=APIRouter(
    prefix='/todos',
    tags=['todos']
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

templates=Jinja2Templates(directory='templates')


class TodoRequest(BaseModel):
    title:str=Field(min_length=3)
    description:str=Field(min_length=3,max_length=100)
    priority:int=Field(gt=0,lt=6)
    completed:bool


def redirect_to_login():
    redirect_response=RedirectResponse(url='/auth/login-page',status_code=status.HTTP_302_FOUND)
    redirect_response.delete_cookie(key='access_token')
    return redirect_response

###Pages###
#when user visits /todos/todo-page endpoint  we are going to show all the todos belonging to that user and we will also user to edit n delete n update todos within the html page
@router.get("/todo-page")
async def render_todo_page(request:Request,db:db_dependency):
    try:
        user=await get_current_user_from_token(request.cookies.get('access_token'))
        if user is None:
            return redirect_to_login()
        
        todos=db.query(Todos).filter(Todos.owner_id==user.get('id')).all()

        return templates.TemplateResponse("todos.html",{"request":request,"todos":todos,"user":user})

    except:
        return redirect_to_login()
    


@router.get("/add-todo")
async def render_add_todo_page(request:Request):
    try:
        print(f"DEBUG: All cookies: {request.cookies}")  # Debug log
        token = request.cookies.get('access_token')
        print(f"DEBUG: Token from cookie: {token}")  # Debug log
        user=await get_current_user_from_token(token)
        print(f"DEBUG: User decoded: {user}")  # Debug log
        if user is None:
            print("DEBUG: User is None, redirecting to login")  # Debug log
            return redirect_to_login()
        
        return templates.TemplateResponse("add-todo.html",{"request":request,"user":user})

    except Exception as e:
        print(f"DEBUG: Exception occurred: {e}")  # Debug log
        return redirect_to_login()
    

@router.get("/edit-todo-page/{todo_id}")
async def render_edit_todo_page(request:Request,todo_id:int,db:db_dependency):
    try:
        
        token = request.cookies.get('access_token')
        user=await get_current_user_from_token(token)
        print(f"DEBUG: User decoded: {user}")  # Debug log
        if user is None:
            print("DEBUG: User is None, redirecting to login")  # Debug log
            return redirect_to_login()
        
        todo=db.query(Todos).filter(Todos.id==todo_id).first()
        
        return templates.TemplateResponse("edit-todo.html",{"request":request,"user":user,"todo":todo})

    except Exception as e:
        print(f"DEBUG: Exception occurred: {e}")  # Debug log
        return redirect_to_login()
    


###Endpoints###

#fetching all the todos from the database of a specific user
@router.get("/",status_code=status.HTTP_200_OK)
async def read_all(user:user_dependency,db:db_dependency): 

    if user is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,
                                detail='Authentication Failed')
    
    return db.query(Todos).filter(Todos.owner_id==user['id']).all() #this is going to return all the records from our todos table

#fetch a single todo from the database based on id
@router.get("/todo/{todo_id}",status_code=status.HTTP_200_OK)
async def read_todo(user:user_dependency, db:db_dependency ,todo_id:int=Path(gt=0)):
     
    if user is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,
                                detail='Authentication Failed')
    
    todo_model=db.query(Todos).filter(Todos.id==todo_id)\
        .filter(Todos.owner_id==user.get('id')).first()
    if todo_model is not None:
         return todo_model
    raise HTTPException(status_code=404,detail="Todo not found")

"""
{
  "title": "learn fastapi",
  "description": "so i can learn how to create fastapi endpoints",
  "priority": 5,
  "completed": false
}   example body here false is starting with small f
"""

#after adding user_dependency to create_todo function now only authenticated users can create todos
#in swagger docs when u try to create todo it will say unauthenticated first to add a new todo we need to click on that lock symbol and submit username and password and then click on authorize
#after the above steps u will be able to add a todo to database

@router.post("/todo",status_code=status.HTTP_201_CREATED)
async def create_todo(user:user_dependency,todo_request:TodoRequest,db:db_dependency):

    if user is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,
                                detail='Authentication Failed')
    
    todo_model=Todos(**todo_request.model_dump(),owner_id=user['id']) #here we are unpacking the todo_request object to get all the attributes of the object and passing it to the Todos class constructor to create a new todo_model object
    db.add(todo_model)
    db.commit() #this is going to commit the changes to the database

#updating a todo in the database based on id
@router.put("/todo/{todo_id}",status_code=status.HTTP_204_NO_CONTENT)
#this todo_request should be before path parameter todo_id
async def update_todo(user:user_dependency,todo_request:TodoRequest,db:db_dependency,todo_id:int=Path(gt=0)):

    if user is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,
                                detail='Authentication Failed')
    
    todo_model=db.query(Todos).filter(Todos.id==todo_id)\
        .filter(Todos.owner_id==user.get('id')).first()
    
    if todo_model is None:
        raise HTTPException(status_code=404,detail="Todo not found")
    
    todo_model.title=todo_request.title
    todo_model.description=todo_request.description
    todo_model.priority=todo_request.priority
    todo_model.completed=todo_request.completed

    db.commit() #this is going to commit the changes to the database

#deleting a todo from the database based on id
@router.delete("/todo/{todo_id}",status_code=status.HTTP_204_NO_CONTENT)
async def delete_todo(user:user_dependency,db:db_dependency,todo_id:int=Path(gt=0)):
    if user is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,
                                detail='Authentication Failed')
    todo_model=db.query(Todos).filter(Todos.id==todo_id)\
        .filter(Todos.owner_id==user.get('id')).first()
    if todo_model is None:
        raise HTTPException(status_code=404,detail="Todo not found")
    db.query(Todos).filter(Todos.id==todo_id)\
        .filter(Todos.owner_id==user.get('id')).delete()
    db.commit()