"""
here we will have our url string with which we will be able to connect our fastapi application with database
here we are going to use the sqlLite rdbms

To work with databases we need to install SQLALchemy #pip install sqlalchemy
SQLALchemy is an ORM (Object relational Mapping) with which we will be create a database , connect to database and perform CRUD operations on the database
"""

#for sqllite database we need to uncomment below line
SQLALCHEMY_DATABASE_URL="sqlite:///./todosapp.db"


"""for connecting our fastapi application to postgres production database it requires installation of this library in our env -->psycopg2-binary
    admin is the password of our postgres database , host name and database name should be same as we created in pgadmin here hostname is localhost and
    database name is TodoApplicationDatabase
"""

POSTGRES_DATABASE_URL='postgresql://postgres:admin@localhost/TodoApplicationDatabase'

"""for connecting our fastapi application to mysql production database it requires installation of this library in our env -->pymysql
    admin is the password of our mysql database , 127.0.0.1:3306  location on our localmachine of mysql and
    database name is TodoApplicationDatabase
"""
Mysql_DATABASE_URL='mysql+pymysql://root:admin@127.0.0.1:3306/todoapplicationdatabase'

"""
next we need to create an engine for our application , with which we will be able to manage the connections with the database 
i.e to open and close connections with the database
for this we need to import create_engine from sqlalchemy
"""

from sqlalchemy import create_engine

engine=create_engine(SQLALCHEMY_DATABASE_URL,connect_args={"check_same_thread":False})  #for sqlalchemy
 
# engine=create_engine(POSTGRES_DATABASE_URL) #connect_args are not required for postgres database , postgres
   
# engine=create_engine(Mysql_DATABASE_URL) #for mysql database , connect_args are not required for mysql database
"""
here we are passing connect_args={"check_same_thread":False} because sqlLite by default is single threaded
but our fastapi application is multi threaded so to avoid any conflicts we are passing this argument

now we need to create a session local class and each instance of this session local class will be a database session
this requires us to import sessionmaker from sqlalchemy.orm
"""

from sqlalchemy.orm import sessionmaker

sessionLocal=sessionmaker(autocommit=False,autoflush=False,bind=engine)

#we are setting autocommit and autoflush to false because we want to have control over when we want to commit our changes to the database and when we want to flush our changes to the database
#bind=engine is used to bind the engine we created earlier to the session local class when we create an instance of the session local class i.e when we use session local() to create a database session

#lets create a database object with which we can interact with the database for this we need to import declarative_base from sqlalchemy.ext.declarative

from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()

