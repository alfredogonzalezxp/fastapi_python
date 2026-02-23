from fastapi import APIRouter
from app.api.v1.endpoints import users, courses, health

api_router = APIRouter() #Instance of APIRouter.
"""
Instead of putting all your API code in one file 
(like main.py), you use this router to bundle together 
"sub-routers" from different files. This keeps your code 
clean and modular.

app/api/v1/endpoints/users.py).
prefix="/users": All endpoints defined inside users.router 
will automatically have /users added to the start of their URL.

Example: A route defined as @router.get("/") inside users.py 
will become GET /users/. A route @router.get("/me") 
becomes GET /users/me.

In the case that prefix is empty string  in endpoints.health.py
is added GET /health.

@router.get("/health")
def health_check():
    return "Ok..Running"

tags=["users"]: In the automatic API documentation 
(Swagger UI), all operations from this router will be 
grouped under the heading "users".



"""
api_router.include_router(users.router, prefix="/users", tags=["users"])
api_router.include_router(courses.router, prefix="/courses", tags=["courses"])
api_router.include_router(health.router, prefix="", tags=["health"])