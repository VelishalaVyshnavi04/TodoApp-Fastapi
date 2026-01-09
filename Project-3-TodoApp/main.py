"""
in this project we will  include Full SQL Database , Authentication with JWT tokens ,Authorization ,
hashing passwords before we store them in Data base , we will also be creating new Todo Table 

in the todos project we are going to create we will be to check n uncheck n also be also to prioritize the todo tasks

here in this file we are going to create our actual table in dtabase with the help of database.py and models.py file 
"""
"""We need to install some dependencies for our fastapi application they are : 
Aiofiles -->pip install aiofiles  
Jinja2 -->pip install jinja2 """

from fastapi import FastAPI,Request,status
from routers import auth,todos,admin,users
from database import engine
from models import Base 
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from starlette.responses import RedirectResponse


app=FastAPI()

"""
 in database.file in sqlalchemy database url we specified to create a sqlite database with the name todos.db inside the current directory which is our current project directory (Project-3-TodoApp)
 this will happen automatically when we run this application for the first time if the database does not already exist
 this line will create all the tables inside our database that we have defined inside our models.py file
 below line will create everything from our datapase.py and models.py file to be able to create a new database that had a new table of todos with all of the columns that we laid out in our models.py file 
 """
Base.metadata.create_all(bind=engine)  #this line will only run if our todos.db dont exist

"""if we go back to our models and if we enhance our models by adding new columns to our todos table and if we want those changes to be reflected inside our database we need to use alembic for that which we are going to see later
 the simplest technique is to delete the existing todos.db file and then run this main.py file again to create a new database with the updated table structure"""


templates=Jinja2Templates(directory='templates')

#it says like when ever there is a request for static files like css ,js or images look for those files inside the static directory
#and also like hey fastapi when u render this html file make sure u find the information inside our static directory which are going to be our static files 
app.mount('/static', StaticFiles(directory='static'), name='static')

#when we want a html file in response we need to need to accept the request that is coming in and send that request in response that is requirement
@app.get('/')
def test(request:Request):
    # return templates.TemplateResponse('home.html', {"request": request})
    return RedirectResponse(url='/todos/todo-page',status_code=status.HTTP_302_FOUND)

@app.get('/healthy')
def health_check():
    return {'status':'Healthy'}



#including the router from auth.py file
app.include_router(auth.router)

#including the routers from todos.py file
app.include_router(todos.router)

#including the routers from admin.py file
app.include_router(admin.router)

#including the routers from users.py file
app.include_router(users.router)


#now our todos database is created now lets install SQLite on our machine to be able to view the database and the tables inside it and play around using query commands from terminal
#for this we can follow the instructions from this link https://www.sqlite.org/download.html  --> Precompiled Binaries for Windows  --> sqlite-tools-win-x64-3510100.zip
# https://deloittedevelopment.udemy.com/course/fastapi-the-complete-course/learn/lecture/29025832#overview  refer this video for sqllite3  download and install sqlite3 on windows machine and set env variables
#after installing sqlite we can use the terminal to navigate to our project directory where our todos.db is there tp interact with the db n execute queries
#to interact with the database we need to open the terminal and navigate to the project directory where our todos.db file is located , then next we need to run the command sqlite3 todos.db or C:\sqlite3\sqlite3.exe todos.db to get the sqlite prompt
#.schema --> command to show all the tables that are currently in our sqlite3 database
"""
insert some data into table  --> insert into todos(title,description,priority,completed) value
s('Go to the store','Pickup eggs', 5,False); 
while performing operations in sqlite if u get ... it means they are errors
select * from todos; --> 1|Go to the store|Pickup eggs|5|0  here id is getting created automatically because we have id  as primary key which is  not null and its get automatically generated and incremented based on number of created records
when u do select * from todos; we are not getting columns if u want to get the columns also means run this command -->.mode column , if u want all these records of table in box run command as .mode box
delete from todos where id=4; here we deleted a row with id of 4 next when u create another row that row gets id of 4 , it checks the number of rows and assigns the next number to the new row 
"""

