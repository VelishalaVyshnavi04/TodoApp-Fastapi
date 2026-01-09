from sqlalchemy import  create_engine, text
from sqlalchemy.pool import StaticPool
from sqlalchemy.orm import sessionmaker
from database import Base
from main import app
from fastapi.testclient import TestClient
from models import Todos,Users
import pytest
from routers.auth import bcrypt_context

SQLALCHEMY_DATABASE_URL="sqlite:///./testdb.db"

engine=create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread":False},
    poolclass=StaticPool
    )

""" 
StaticPool keeps a single database connection alive and reuses it for all requests instead of creating new connections each time.

This is useful for testing with SQLite in-memory databases because creating multiple connections would create separate isolated databases, but StaticPool ensures all your tests use the same database instance.

In production, you'd use a different pool (like the default) that creates multiple connections for performance, but for tests, one shared connection is simpler and faster.
"""

TestingSessionLocal=sessionmaker(autocommit=False,autoflush=False,bind=engine)

Base.metadata.create_all(bind=engine)  #this line will create all the tables inside our test database that we have defined inside our models.py file for testing purpose

def override_get_db():
    db=TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


def override_get_current_user():
    return {'username':'codingwithrobytest','id':1,'user_role':'admin'}


#this client is going to be used to make requests to our fastapi application in our test cases
client=TestClient(app)


#we are mocking a todo and save it to the test database before we run the test case
@pytest.fixture()
def test_todo():
    todo=Todos(
        title="Learn to code",
        description="Need to learn everyday",
        priority=5,
        completed=False,
        owner_id=1
    )

    db=TestingSessionLocal()
    db.add(todo)
    db.commit()
    yield todo #deleting all the records from todos table after test is done  this is done by yield statement
    with engine.connect() as connection:
        connection.execute(text("DELETE FROM todos")) 
        connection.commit()
#delete everything from the test database after tests are done because we want to make sure that its a clean slate each time we run the tests
#because we want every testable function to be completely isalated from one another


#we are mocking a user and save it to the test database before we run the test case
@pytest.fixture()
def test_user():
    user=Users(
        username="codingwithrobytest",
        email="codingwithroby@email.com",
        first_name="Eric",
        last_name="Roby",
        hashed_password=bcrypt_context.hash("test1234"),
        role="admin",
        phonenumber="1234567890"
)

    db=TestingSessionLocal()
    db.add(user)
    db.commit()
    yield user #deleting all the records from users table after test is done  this is done by yield statement
    with engine.connect() as connection:
        connection.execute(text("DELETE FROM users")) 
        connection.commit()
#delete everything from the test database after tests are done because we want to make sure that its a clean slate each time we run the tests
#because we want every testable function to be completely isalated from one another

