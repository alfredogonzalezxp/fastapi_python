import uvicorn
import os
import sys

r"""
1. __file__: This is a special variable that holds the path 
of the current script file.
2. os.path.abspath(__file__): This converts the script's 
path to a full absolute path (e.g., 
C:\Users\Alfrredo\Documents\python\fastapi\run.py
).
3. os.path.dirname(...): This strips away the filename 
(run.py) and returns just the directory path 
(e.g., C:\Users\Alfrredo\Documents\python\fastapi).
4. sys.path.append(...): This adds that directory to sys.path, which is the list of locations Python looks into when you try to import something.
"""

# Add the current directory to sys.path to ensure 'app' module is found
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

""""app.main:app": This tells Uvicorn where to find your
 application. app.main: This refers to the file app/main.py
app: This is the name of the FastAPI instance in app/main.py.

reload=True: This enables auto-reloading of the server 
when changes are detected in your code. 
"""

if __name__ == "__main__":
    uvicorn.run("app.main:app", host="127.0.0.1", port=8000, reload=True)

"""
This is the flow of the application:
1. The user requests a resource.
2. The request is intercepted by the router.
3. The router dispatches the request to the appropriate controller.
4. The controller processes the request and returns a response.
5. The response is sent back to the user.
Summary: run.bat -> run.py -> app/main.py
"""