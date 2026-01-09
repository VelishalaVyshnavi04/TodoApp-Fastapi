"""now our main.py and auth.py are both running on 8000 port (before it was same as in main.py where we created app=FastAPI() and @app.get() now we changed to route)while accessing one file api we cant access other files api endpoints
this problem we are going to solve using router --> to implement this we need to import APIRouter from fastapi
this APIRouter will allow us to able to route to auth.py file from main.py
"""

from datetime import timedelta, timezone,datetime
from typing import Annotated
from fastapi import APIRouter,Depends, HTTPException,Request
from pydantic import BaseModel,Field
from models import Users
from passlib.context import CryptContext #for hashing password
from sqlalchemy.orm import Session
from database import sessionLocal
from starlette import status
from fastapi.security import OAuth2PasswordRequestForm,OAuth2PasswordBearer
from jose import jwt,JWTError
from fastapi.templating import Jinja2Templates

#creating router instance

router = APIRouter(
    prefix='/auth',
    tags=['auth']

)  #with this now we are going to divide our app with a new title of auth  which will show all auth apis and all the endpoints inside this auth.py file will be prefixed with /auth , see swagger docs u will understand better

SECRET_KEY = '197b2c37c391bed93fe80344fe73b806947a65e36206e05a1a23c2fa12702fe3'
ALGORITHM = 'HS256'

"""
When a user logs in, we pass in the username and password, we return a JWT. And now each API endpoint that needs security or authorization.
We're going to verify the JWT that the client is going to pass in to make sure that it's secure and it hasn't been messed with.

learning how to decode a JWT. And now decoding a JWT is going to be used often in this course because that's the only way to be able
to verify that a JWT is authenticated.
 
this requires to import oAuth2PasswordBearer from fastapi.security 

In the header of every API endpoint we're going to be passing in this bearer token, which is a JWT,

we're just telling fast API to check the bearer token in the header for this JWT before we process the request

"""


bcrypt_context=CryptContext(schemes=["bcrypt"],deprecated="auto") #creating bcrypt context instance #no need to go into details it is just setup which is required to achieve hashing
oauth2_bearer=OAuth2PasswordBearer(tokenUrl='auth/token') #this parameter tokenUrl is the url where the client will send the username and password to get the token
#so we need to just verify the token as a dependency in our api request 

class CreateUserRequest(BaseModel):
    username:str
    email:str
    first_name:str
    last_name:str
    password:str
    role:str
    phone_number:str


class Token(BaseModel):
    access_token:str
    token_type:str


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

templates=Jinja2Templates(directory='templates')

### Pages ###

@router.get("/login-page")
def render_login_page(request:Request):
    return templates.TemplateResponse("login.html",{"request":request})

@router.get("/register-page")
def render_register_page(request:Request):
    return templates.TemplateResponse("register.html",{"request":request})


###Endpoints these below are not technically templates but they all work together###
def authenticate_user(username:str,password:str,db):
    user=db.query(Users).filter(Users.username==username).first()
    if not user:
        return False
    if not bcrypt_context.verify(password,user.hashed_password): #bcrypt will internally hash the password sent as param here and compare it with the hashed password stored in db
        return False
    return user

def create_access_token(username:str,user_id:int,role:str,expires_delta:timedelta):

    encode={'sub':username,'id':user_id,'role':role} #now when we get a json token we can decode this jwt if its authenticate to find the username and user id
    expires=datetime.now(timezone.utc)+expires_delta
    encode.update({'exp':expires})
    return jwt.encode(encode,SECRET_KEY,algorithm=ALGORITHM)

async def get_current_user(token:Annotated[str,Depends(oauth2_bearer)]):
    try:
        payload=jwt.decode(token,SECRET_KEY,algorithms=[ALGORITHM])
        username:str=payload.get('sub')
        user_id:int=payload.get('id')
        user_role:str=payload.get('role')

        if username is None or user_id is None:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,
                                detail='could not validate user.')
        
        return {'username': username, 'id': user_id,'user_role': user_role}

    except:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,
                                detail='could not validate user.')

# Helper function to decode token from cookie for template rendering
async def get_current_user_from_token(token:str):
    try:
        if token is None:
            return None
        payload=jwt.decode(token,SECRET_KEY,algorithms=[ALGORITHM])
        username:str=payload.get('sub')
        user_id:int=payload.get('id')
        user_role:str=payload.get('role')

        if username is None or user_id is None:
            return None
        
        return {'username': username, 'id': user_id,'user_role': user_role}

    except:
        return None


@router.post("/",status_code=status.HTTP_201_CREATED)
async def create_user(db:db_dependency,create_user_request:CreateUserRequest):
    # create_user_model=Users(**create_user_request.model_dump()) 
    #we are not using this above line because in our models we have file hashed_password field but here we are representing it as password in createuserrequest class
    #so we will be following the above approach
    """we are going to hash the password using Bcrypt hashing algorithm
       for this we require to install 2 dependencies they are passlib and bcrypt  pip install bcrypt==4.0.1
       make sure u install this version of bcrypt because bcrypt n passlib should be compatible with each other """

    # Check if username already exists
    existing_user = db.query(Users).filter(Users.username == create_user_request.username).first()
    if existing_user:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,
                          detail='Username already exists')
    
    # Check if email already exists
    existing_email = db.query(Users).filter(Users.email == create_user_request.email).first()
    if existing_email:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,
                          detail='Email already exists')

    create_user_model=Users(
        email=create_user_request.email,
        username=create_user_request.username,
        first_name=create_user_request.first_name,
        last_name=create_user_request.last_name,
        hashed_password=bcrypt_context.hash(create_user_request.password),
        role=create_user_request.role,
        is_active=True,
        phonenumber=create_user_request.phone_number
    )

    db.add(create_user_model)
    db.commit()

"""
install multipart in the environment -->pip install python-multipart
with python-multipart we will be able to accept form data and submit forms to our application
we will not be using a normal form we will be using oAuth2 form which is special form provided by fastapi to handle authentication
it is a special kind of form that will be slightly more secure and will have its own portal on swagger ui
for this we need to import OAuth2PasswordRequestForm from fastapi.security
once we import we need to this as dependency injection for our api endpoint
"""
    
@router.post("/token",response_model=Token)
async def login_for_access_token(form_data:Annotated[OAuth2PasswordRequestForm,Depends()],
                                 db:db_dependency):
    
    user=authenticate_user(form_data.username,form_data.password,db)
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,
                                detail='could not validate user.')
    """now we are going to retuen JWT token if user authentication is successfull else we will return string as failed authentication
       for that first we need to create a JWT token , for this we need to install a library named ->pip install "python-jose[cryptography]"
       after installing we need to import jwt from jose
       jwt needs a secret and algorithm to create a token
    """
    
    token=create_access_token(user.username,user.id,user.role,timedelta(minutes=20))
    #if we keep our generated tokem which is present in ui in https://jwt.io we will be able to see the payload containing username and user id
    return {'access_token': token, 'token_type': 'bearer'}    #we are returning a dict because user need to know that this is a bearer token

"""
after creating the route we need to make sure to include this router of auth.py file into main.py file
which specifies that this auth.py is route of the main application
when a user re-logins we will hash the password typed by the user and compare it with the hashed password stored in the database in this way we are implementing validation and authentication
"""

