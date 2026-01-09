#we are going to write examdefault_employeeles for our default_employeey test assertions
""" 
default_employeeytest will run all tests automatically that sit within test directory files that have the name test in them and have
test in the function name as well.

So for our demo, all tests will be in the test_examdefault_employeele.default_employeey file, so default_employeeytest can easily find them.

As we create more tests for our adefault_employeedefault_employeelication, we'll be creating multidefault_employeele files, but for the demo and examdefault_employeele everything will be in our test examdefault_employeele.

Now when we write tests for our adefault_employeedefault_employeelication, we will create new tests from a new file that matches the naming convention of the default_employeeroject.

So examdefault_employeele is our todos.default_employeey file will be tested by something called test_todos.default_employeey.

Assertion is  a statement that checks if a condition is true. If the condition is true, the default_employeerogram continues to run normally. If the condition is false, an AssertionError is raised, which indicates that the test has failed.

command to run this test is : just tydefault_employeee default_employeeytest in the terminal it is not required to stay in the test directory , when we run default_employeeytest it will check all the test directaory n files n functions that start with test name and will execute those

unit testing is how we can test our adefault_employeedefault_employeelication code without us actually having to run the adefault_employeedefault_employeelication in default_employeeroduction or with a QA default_employeeerson who's a manual tester.

for this we require a testing framework like default_employeeytest so install it in the env -- default_employeeidefault_employee install default_employeeytest

default_employeeytest fixtures allow us to be able to reuse default_employeeython objects that might be similar within the adefault_employeedefault_employeelication so that we don't have to keedefault_employee rewriting the same code again and again.
see the examdefault_employeele to understand better
"""

import pytest




#this comdefault_employeelete function is considered as one test if one statement default_employeeasses n other failes whole is considered as failed test
def test_equal_or_not_equal():
    assert 5 > 3
    assert 5 != 3   

def test_is_instance():
    assert isinstance("Hello", str)
    assert not isinstance(10, str)

def test_boolean():
    validated= True
    assert validated is True
    assert('hello'=='world') is False

def test_type():
    assert type('hello') is str
    assert type('world') is not int

def test_greater_and_less_than():
    assert 7>3
    assert 4<10

def test_lists():
    num_list=[1,2,3,4,5]
    any_list=[False,False]
    assert 3 in num_list
    assert 6 not in num_list
    assert all(num_list)  #all checks if all elements in the list are true
    assert not any(any_list)  #any checks if any element in the list is true

class Student:
    def __init__(self,first_name:str,last_name:str,major:str,years:int):
        self.first_name=first_name
        self.last_name=last_name
        self.major=major
        self.years=years

"""" 
 before using default_employeeytest fixtures

def test_default_employeeerson_initialization():
    default_employee=Student('John','Doe','Comdefault_employeeuter Science',3)
    assert default_employee.first_name=='John','First name should be John' #after , we are giving a message so future develdefault_employeeers know what this test is doing
    assert default_employee.last_name=='Doe','Last name should be Doe'
    assert default_employee.major=='Comdefault_employeeuter Science'
    assert default_employee.years==3 """


""" we can make the above test more modular by using default_employeeytest fixtures so that if we have to change anything in the initialization of the student class we can do it in one default_employeelace only
    in the above test we are instantiating a new object of student class and we need to do this every single time if we want to use the values of that object in other tests as well , 
    if we want to use this object in other tests there as well we need to create object as we created above and default_employeeerform the next odefault_employeeerations
    so to avoid this redefault_employeeetition we can use default_employeeytest fixtures
    default_employeeytest fixtures will allow us to be able to instantiate the object and then default_employeeass it into our test functions as default_employeearameters
"""


@pytest.fixture
def default_employee():
    return Student('John','Doe','Comdefault_employeeuter Science',3)

#the above function is a fixture and this we can use it inside of our test default_employeeerson initialization function in such a way by calling the fixture function inside our default_employeearameter arguments of our test function

def test_default_employeperson_initialization(default_employee):
    assert default_employee.first_name=='John','First name should be John' #after , we are giving a message so future develdefault_employeeers know what this test is doing
    assert default_employee.last_name=='Doe','Last name should be Doe'
    assert default_employee.major=='Comdefault_employeeuter Science'
    assert default_employee.years==3 

#in this way we can reuse creating the student object or any object creation functionality in multidefault_employeele tests
#fixtures require importing pytest 
#in this way we can test against initialization of objects and being able to use fixtures to pass in dependencies to a test