from datetime import timedelta
from typing import Annotated
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from app.api import deps
from app.core import security, config
from app.schemas.user import UserCreate, UserUpdate, UserResponse, Token
from app.services import user_service
from app.repositories import user_repo
# Above schemas.user is like types in typescript UserResponse has
# all the fields of User, is the class
"""
    id: int
    name: str
    rol: str
    courses: List[CourseResponse] = []
"""
router = APIRouter()
"""
Response_model: This tells FastAPI what "shape" the data 
needs to be in before sending it back to the client.

list[UserResponse]: This means the function must return a 
list where every item inside follows the structure of the 
UserResponse.

skip: int = 0:
This is used for pagination. It tells the databse how many 
records to "skip" before starting to return results.

limit: int = 100:
This is used for pagination. It limits the number of 
records returned in the response.

Session = Depends(deps.get_db):
This is a dependency that provides a database session 
to the function. It ensures that the session is 
closed after the function is done.
"""
@router.get("/", response_model=list[UserResponse])
def read_users(skip: int = 0, limit: int = 100, db: Session = Depends(deps.get_db)):

    """
    user_repo.get_users(...):
    You are calling the 
    get_users
     function defined in 
    app/repositories/user_repo.py
    .
    This keeps your API code clean by moving the raw SQL/ORM 
    queries out of the route handler.

    db:
    Passes the active Database Session to the function so it can 
    connect and execute the query.

    skip=skip:
    Passes the pagination parameter. It tells the executed SQL 
    query to ignore the first X results (e.g., "skip the first 10 
    results").

    limit=limit:
    Passes the limit parameter. It restricts the SQL query to 
    return only Y results at a time (e.g., "give me only 100 
    users").

    users = ...:
    The result (a list of User objects) is stored in the 
    users variable, which is then returned by your API endpoint.
    """
    users = user_repo.get_users(db, skip=skip, limit=limit)
    return users
"""
so this @router.post("/", response_model=UserResponse)
"/" is /users abd userResponse is the shema.UserResponse 

Yes, exactly! You are 100% correct on both points.
"""
@router.post("/", response_model=UserResponse)
def create_user(user: UserCreate, db: Session = Depends(deps.get_db)):
    """
    db: Session = Depends(deps.get_db) (The Database Connection):
    Dependency Injection: This calls deps.get_db, which is a 
    helper function that sets up a fresh database session.
    Lifecycle Management: It ensures the session is created 
    before your function runs and—most importantly—closed 
    automatically after your function finishes (even if errors 
    occur).

    Reason: Business Logic (Validation)

    If you look at 
    app/services/user_service.py, you will see it does something 
    important before calling the database:

    # app/services/user_service.py
    def create_user(db: Session, user: UserCreate):
        # Check if user exists
        db_user = user_repo.get_user_by_email(db, email=user.email)
        if db_user:
            raise ValueError("Email already registered") # <--- BUSINESS LOGIC
        return user_repo.create_user(db=db, user=user)

    The service make the user_repo and here is where the validation is make
    It enforces a rule: "You cannot create a user if the email is 
    already taken." This is a business rule. The "Repository" 
    layer (user_repo) usually just blindly saves/retrieves data. 
    The "Service" layer (user_service) enforces the rules of your 
    application.

    So. in this context the service is used when i apply a 
    busines logic with the database like compare values and 
    all that stuffs.

    Yes, that is exactly right!

    Service Layer = The "Brain" (Business Logic) This is where 
    you make decisions, compare values, calculate things, or 
    coordinate multiple steps.
    """
    try:
        db_user = user_service.create_user(db=db, user=user)
        return db_user
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/login", response_model=Token)
def login_for_access_token(form_data: Annotated[OAuth2PasswordRequestForm, Depends()], db: Session = Depends(deps.get_db)):
    """
    "/login":
    Path: This is the specific URL for logging in.
    Full URL: Accessing this likely maps to POST /users/login.
    
    "/login":
    Path: This is the specific URL for logging in.
    Full URL: Accessing this likely maps to POST /users/login.
    response_model=Token:
    Output Schema: This tells FastAPI that the successful 
    response will not be a User object, but a Token object.

     This tells FastAPI to expect the username and password sent 
     as Form Data.  This is strict requirement of the OAuth2 
     specification.
    
     OAuth2PasswordRequestForm is a built-in FastAPI class. It 
     automatically validates that the request contains username 
     and password fields.
    
    Variable Access: Inside your function, you access the data 
    using form_data.username and form_data.password.
    
    db: Session = Depends(deps.get_db):
    Database Connection: Just like in the other functions, this 
    injects a fresh database session so you can look up the user 
    in the database.
    
    do, db and form_data are the parameters of the function. and
    
    You don't get them from your code calling the function 
    manually. FastAPI gets them for you.
    
    This is the "magic" of Dependency Injection.
    
    1. A front end sends data username/password.
    2. FastApi intercepts the request and asks for the 
    OAuth2PasswordRequestForm.
    3. extract validates it, and passes it to your function as
    form_data.
    
    question.
    So this line Depends(deps.get_db)
    gets the database that is active in  the backend isnt?
    thats correct.
    
    Yes, exactly. Bu t it's smarter than just grabbing a "global" 
    active database.
    
    Now where is setting of deps.get_db?
    In session.py
    
    Depends:
    This is a class for Dependency Injection. It acts like a "Delivery Service".
    1. Pauses your function.
    2. Runs the dependency (deps.get_db).
    3. Injects the result (the active db session) into your function parameter 'db'.
    4. Cleanup: It ensures the session is closed automatically after the request finishes.
    
    It's 100% equivalent to saying: "Run the OAuth2PasswordRequestForm 
    logic to extract form data, and put the result here."
    """
    # Yes, exactly!
    # form_data.username comes from the OAuth2PasswordRequestForm.
    # Even though our user model uses 'email' as the identifier,
    # the OAuth2 spec Requires the field to be named 'username'.
    # So the frontend sends: username="user@example.com", password="..."
    user = user_repo.get_user_by_email(db, email=form_data.username)
    if not user or not security.verify_password(form_data.password, user.password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token_expires = timedelta(minutes=config.settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = security.create_access_token(
        data={"sub": user.email}, expires_delta=access_token_expires
    )
    return {"access_token": access_token, "token_type": "bearer"}

@router.get("/me", response_model=UserResponse)
def read_users_me(current_user: Annotated[UserResponse, Depends(deps.get_current_user)]):
    """
    @router.get("/me"):
    This endpoint allows an authenticated user to retrieve their own profile information.
    The "/me" path is a common convention for "the currently logged-in user".
                                                                                                                                                                                            
    Annotated[UserResponse, Depends(deps.get_current_user)]:
    This is the key part! 
    1. It calls `deps.get_current_user` (which we looked at in deps.py).
    2. That function checks the "Authorization" header for a valid token.
    3. If valid, it finds the user in the database and returns it.
    4. If invalid, it throws an error before this function even runs.

    So, by the time `read_users_me` starts, `current_user` is GUARANTEED to be a valid User object.
    """
    return current_user

@router.put("/{user_id}", response_model=UserResponse)
def update_user(
    user_id: int,
    user_update: UserUpdate,
    db: Session = Depends(deps.get_db),
    current_user: UserResponse = Depends(deps.get_current_user)
):
    """
    PUT /users/{user_id}
    Updates a user's information. Requires authentication.
    Only sends the fields you want to change (partial update).
    """
    try:
        return user_service.update_user(db=db, user_id=user_id, user_update=user_update)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))

@router.delete("/{user_id}", response_model=UserResponse)
def delete_user(
    user_id: int,
    db: Session = Depends(deps.get_db),
    current_user: UserResponse = Depends(deps.get_current_user)
):
    """
    DELETE /users/{user_id}
    Deletes a user from the database. Requires authentication.
    Returns the deleted user data.
    """
    try:
        return user_service.delete_user(db=db, user_id=user_id)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
