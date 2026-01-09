from fastapi.testclient import TestClient #this TestClient enables us create a client for our app i,e app=FastAPI()
from fastapi import status
import pytest
from main import app

#now we want to connect our client(app) to our test client with our app inside
#app is our client in main.py

client=TestClient(app)

def test_return_healthy_check():
    response=client.get('/healthy')
    assert response.status_code==status.HTTP_200_OK
    assert response.json()=={'status':'Healthy'}