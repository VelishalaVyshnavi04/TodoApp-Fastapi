"""
Models is a way for SQL alchemy to be able to understand what kind of database tables we are going to create in our database
Models is a way for SQL alchemy to be able to map the database tables to python classes
in models.py file first we need to import thr Base from database.py file
in this application we are going to have two tables one is users table and other is todos table
the relationship between these tables is one to many from user -> todo table and is built using foreign key 
owner column in todos table is foreign key that references the id column (primary key) in users table
foreign key references the primary key of another table to establish a relationship between the two tables
"""
from database import Base
from sqlalchemy import Column,Integer,String,Boolean,ForeignKey

#this class users is going to represent our users table inside our database
class Users(Base):
    __tablename__="users" #this is way for sql alchmey to know what to name this table inside our database

    id=Column(Integer,primary_key=True,index=True) 
    email=Column(String,unique=True)
    username=Column(String,unique=True)
    first_name=Column(String)
    last_name=Column(String)
    hashed_password=Column(String)  
    """when user enters password we hash it and check the hashed passowrd stored in db to authenticate user , here no developer will ever see the plain text password
    and even if database is hacked the hacker will not be able to see the plain text password """
    is_active=Column(Boolean,default=True)
    role=Column(String)
    phonenumber=Column(String)


#this class Todos is going to represent our todos table inside our database
class Todos(Base):
    __tablename__="todos"  #this is way for sql alchmey to know what to name this table inside our database
    id=Column(Integer,primary_key=True,index=True) #this is going to represent the id column inside our todos table
    #index ia a way for us to increase performance by telling our database that this is indexable which means its going to be unique and we will be able to find it directly and its going to increase performance just slightly
    # index=True is used to create an index on this column to make the queries faster , to increase performance slightly
    title=Column(String)
    description=Column(String)
    priority=Column(Integer)
    completed=Column(Boolean,default=False)
    owner_id=Column(Integer,ForeignKey("users.id")) #foreign key references the primary key of another table to establish a relationship between the two tables  
    
    