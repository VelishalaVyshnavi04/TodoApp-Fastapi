"""
within Project two, we're still going to be dealing with book API endpoints where our book.API endpoints are going to be a little bit more sophisticated.

Now our new information will include Data validation , exception handling ,  status codes, swagger configuration and Python request objects.

within Project two, we're still going to be working with books.But like I said before, these books are going to be real Python objects.
To be able to do this, we need to create a new class called Book.In this new class that we call book is going to be the object of books that we're going to use throughout
this project.
"""

from fastapi import FastAPI,Path,Query,HTTPException
from pydantic import BaseModel,Field  #pydantic comes pre-installed with fastapi
from typing import Optional
"""before we returned just 200 status code if fast api endpoint request was successfull 
now to implement the functionality of adding status code response for sucesssfull api endpoint request
for this we need to import status from starlette  which is pre-installed with fastapi"""
from starlette import status

"""
 status_code:200 #something is returned from the server
 status_code:201 #something is created on the server
 status_code:204 #something is updated or deleted on the server but nothing is returned from the server
"""

app=FastAPI()

class Book:
    id:int  
    title:str
    author:str
    description:str
    rating:int
    published_date:int

    def __init__(self,id,title,author,description,rating,published_date):
        self.id=id
        self.title=title
        self.author=author
        self.description=description
        self.rating=rating
        self.published_date=published_date


#we are going to use pydantic which comes up with fastapi for data validation so that we will have valid book data when we create a new book
#now we are going to create a different request model for data validation  , field data validation on each variable/element 
#here BaseModel is pydantics model , when we inherit BaseModel we get a little bit more functionality for data validation
#Field is a way by which we are going to add data validation on the request that is coming , we need to import Field from pydantic

class BookRequest(BaseModel):
    id:Optional[int]=Field(description='ID is not needed on create',default=None)  #assigning  None value  for optional parameters is mandatory in pydantic version 2 
    title:str = Field(min_length=3)
    author:str=Field(min_length=1)
    description:str=Field(min_length=1,max_length=100)
    rating:int=Field(gt=0,lt=6)
    published_date:int=Field(gt=1999, lt=2031)

    """in swagger docs we have example values current as 
    {
    "id": 0,
    "title": "string",
    "author": "string",
    "description": "string",
    "rating": 1
    }   we can change these example values to more meaningful values by adding model_config class variable inside BookRequest (pydantic) class"""


    model_config={
        "json_schema_extra":{
            "example":{
                "title":"A new book",
                "author":"codingwithroby",
                "description":"A new description of a book",
                "rating":5,
                "published_date":2029
            }
        }
    }


BOOKS=[
     Book(1, 'Computer Science Pro', 'codingwithroby', 'A very nice book!', 5 , 2030),
    Book(2, 'Be Fast with FastAPI', 'codingwithroby', 'A great book!', 5, 2030),
    Book(3, 'Master Endpoints', 'codingwithroby', 'A awesome book!', 5, 2029),
    Book(4, 'HP1', 'Author 1', 'Book Description', 2, 2028),
    Book(5, 'HP2', 'Author 2', 'Book Description', 3, 2027),
    Book(6, 'HP3', 'Author 3', 'Book Description', 1, 2026)
]

"""we know 200 is going to be returned when get request is successfull , 
but know we are specifying it more explicitly by adding status_code parameter to @app.get decorator to send this response when get request is successfull"""
@app.get('/books',status_code=status.HTTP_200_OK)
async def read_all_books():
    return BOOKS

#returning book based on it id 
#we are adding data validation to path parameter 
# first we need to import Path from FastAPI , Path is way to us to validate path parameters
#implementing HTTP Exceptions , for this first we need to import HTTPExceptions from FastAPI 
#by using HTTPException class we can raise exceptions with status code and detail message
#here we are raising 404 exception if book with given id is not found

@app.get("/books/{book_id}",status_code=status.HTTP_200_OK)
async def read_book(book_id:int=Path(gt=0)):
    for book in BOOKS:
        if book.id==book_id:
            return book
    raise HTTPException(status_code=404,detail='Item not found')


#filter books based on published date 
#adding data validation to query parameter
#for this first we need to import Query from FastAPI , Query is way to us to validate query parameters
@app.get("/books/publish/",status_code=status.HTTP_200_OK)
async def read_book_by_published_date(published_date:int=Query(gt=1999,lt=2031)):
    books_to_return=[]
    for book in BOOKS:
        if book.published_date==published_date:
            books_to_return.append(book)
    return books_to_return

#filter books based on rating
@app.get("/books/",status_code=status.HTTP_200_OK)
async def read_book_by_rating(book_rating:int=Query(gt=0,lt=6)):
    books_to_return=[]
    for book in BOOKS:
        if book.rating==book_rating:
            books_to_return.append(book)
    return books_to_return

def find_book_id(book:Book):
    book.id=1 if len(BOOKS)==0 else BOOKS[-1].id+1
    return book

#Now just know that each time our web server reloads, the newly created book will disappear And that's okay.We just don't have a database yet in this course.
#when we do post requests again it reflects again 
#added data validation to post request method 
#proper status code for post request is 201(created) where 201 represents something is created on server side
@app.post("/create-book" , status_code=status.HTTP_201_CREATED)
async def create_book(book_request:BookRequest):
    #we need to change the pydantic  book request into book , if the Body of post passes validation mentioned in bookrequest class
    new_book=Book(**book_request.model_dump()) # model_dump retuns the BookRequest object values in key value pairs i.e dict  ** operator will allows us to expand those dictonary keys and values that we get from .model_dump() function into assign these values to the  keyword arguments that are needed  into the BOOK() class constructor
    BOOKS.append(find_book_id(new_book))


#put method to update existing book details
#204 status code means when ever the request is successfull but there is no content to return from the server
@app.put("/books/update_book",status_code=status.HTTP_204_NO_CONTENT)
async def update_book(book:BookRequest):
    book_changed=False
    for i in range(len(BOOKS)):
        if BOOKS[i].id==book.id:
            BOOKS[i]=Book(**book.model_dump())
            book_changed=True
    if not book_changed:
        raise HTTPException(status_code=404,detail='Item not found')

#delete request method
#for delete also we are retuning 204 because we are not creating or returning anything , we are just enhancing or changing something without returing any data 
@app.delete("/books/{book_id}",status_code=status.HTTP_204_NO_CONTENT)
async def delete_book(book_id:int=Path(gt=0)):
    book_deleted=False
    for i in range(len(BOOKS)):
        if BOOKS[i].id==book_id:
            BOOKS.pop(i)
            book_deleted=True
            break
    if not book_deleted:
        raise HTTPException(status_code=404,detail='Item not found')
