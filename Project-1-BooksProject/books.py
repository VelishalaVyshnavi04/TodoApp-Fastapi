""" uvicorn is the web server that gets installed with FastAPI and we use this to start a FastAPI application
    uvicorn books:app --reload or fastapi run books.py or fastapi dev books.py --> command to check the port on which our app is running and to hit the endpoints
    here books is our file name and app is the instance name and --reload reloads everytime when there is a code change in our file"""

"""" swagger is an auto generated documentation that comes with fast API by default
    we can access it by going to /docs endpoint in the browser ex:http://127.0.0.1:8000/docs
    with swagger ui we can see all the endpoints that are created in our application and we can also test those endpoints from there itself"""

""" while building apis , keep smaller n static apis in the beginning and bigger and complex  n dynamic apis in the end , so they dont conflict with each other"""


from fastapi import Body, FastAPI #importing all the dependencies , FastAPI class indirectly

app=FastAPI() #creating an instance of FastAPI class

BOOKS = [
    {'title': 'Title One', 'author': 'Author One', 'category': 'science'},
    {'title': 'Title Two', 'author': 'Author Two', 'category': 'science'},
    {'title': 'Title Three', 'author': 'Author Three', 'category': 'history'},
    {'title': 'Title Four', 'author': 'Author Four', 'category': 'math'},
    {'title': 'Title Five', 'author': 'Author Five', 'category': 'math'},
    {'title': 'Title Six', 'author': 'Author Two', 'category': 'math'}
]
""" The order in which we create apis in the same order when user hits the api , the code checks the matching api in the same order
 and gives the results of first matched api so keep static apis first before creating dynamic apis 
 """

@app.get("/books")   
async def read_all_books():
    """ 
    async is not needed in fast API because if it is a asynchronous function, fast API will add
    the asynchronous functionality behind the scenes.
    """
    return BOOKS


#example of path parameter
"""in path parameter if we have a space in request url we will have %20 in swagger docs we can see this  , %20 is the encoding for space in url"""
"""if we want  to include a space in the path paramter when we are hitting the endpoint we need to include it as %20 --> ex: http://127.0.0.1:8000/books/Title%20One"""
@app.get("/books/{book_title}")
async def read_book(book_title:str):  #book_title:str what ever the user gives in the url endpoint for book_title it gets converted to string
    for book in BOOKS:
        if book.get('title').lower()==book_title.casefold():  # type: ignore #case is a stringer lower function which returns the string in lower case
            return book


#example of query parameter
#query parameters are request parameters that are sent after ? in the url
#query parameters have name and value pair separated by =  ex:name=value ex:http://127.0.0.1:8000/books/?category=math
#the query parameter name which has the value in the url needs to match the name of the parameter in the function definition
#here in the function parameters we will pass the same name which we are using as name of query paraameter in url
#with the help of query parameters we can filter the results based on the parameter value
#we here the name of the query parameter is category so we have an parameter in function with same name 


#filtering based on category using query parameter

@app.get("/books/by-category/")
async def read_category_by_query(category:str):
    books_to_return=[]
    for book in BOOKS:
        if book.get('category').lower()==category.casefold():
            books_to_return.append(book)
    return books_to_return

#api endpoint to get all books from a specific author using query parameter
@app.get('/books/by-author/')
async def read_books_by_author_path(author:str):
    books_to_return=[]
    for book in BOOKS:
        if book.get('author').lower()==author.casefold():
            books_to_return.append(book)
    return books_to_return
        

#we can have mix of query and path parameters too in the same endpoint
#lets build an endpoint that filters on basis of both author and category 
#http://127.0.0.1:8000/books/Author%20Two/?category=science


@app.get("/books/{book_author}/")
async def  read_author_category_by_query(book_author:str,category:str):
    books_to_return=[]
    for book in BOOKS:
        if book.get('author').lower()==book_author.casefold() and book.get('category').lower()==category.casefold():
            books_to_return.append(book)
    return books_to_return




#post request method 
#we will not pass the data that we need to be added in the url instead we will pass the data in the body of the request
"""
Now a post request has an additional area to be able to send data called the body, and you can send
data in the body that can now be used by fast API to be able to use a body of a request.
We need to make sure that we import body from fast API to do this.
get requests dont have a body but post requests have a body
make sure that in the request body for POST request, when we're dealing with strings, it's a double quotation mark and not a single quote.
In Python we can use double quotes or single quotes, but when we're passing it in as a request body,we must use a double quotation mark.
"""

@app.post("/books/create_book")
async def create_book(new_book=Body()):
    BOOKS.append(new_book)
    return BOOKS

#put request method -> to update an existing book details , put request method also has a body like post
#request-url:http://127.0.0.1:8000/books/update_book
#example-body:{"title": "Title Seven", "author": "Author Two", "category": "history"}

@app.put("/books/update_book")
async def update_book(updated_book=Body()):
    for i in range(len(BOOKS)):
        if BOOKS[i].get('title').lower()==updated_book.get('title').casefold():
            BOOKS[i] = updated_book
            
    
#delete request method -> to delete an existing book details

@app.delete("/books/delete_book/{book_title}")
async def delete_book(book_title:str):
    for i  in range(len(BOOKS)):
        if BOOKS[i].get('title').lower()==book_title.casefold():
            BOOKS.remove(BOOKS[i])
            break

