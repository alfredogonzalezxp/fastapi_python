from fastapi import FastAPI
from app.api.v1.router import api_router
from app.core import config
from app.db.base import Base
from app.db.session import engine
"""
Yes, exactly! That is correct.

Here is the precise sequence of what happens when you run your app:

1.  **`main.py` Starts**: Python begins executing `main.py` from line 1.
2.  **The Import**: It reaches `from app.db.session import engine`.
    *   **PAUSE**: Python **pauses** executing `main.py`.
    *   **JUMP**: It jumps to `app/db/session.py` and executes all the code in that file.
    *   **CREATE**: Inside `session.py`, it runs `engine = create_engine(...)`. **This is the moment the engine is created.**
    *   **RETURN**: Once `session.py` is finished, it brings the `engine` object back to `main.py`.
3.  **`main.py` Resumes**: Now that it has the `engine`, it continues.
4.  **Create Tables**: It reaches `Base.metadata.create_all(bind=engine)`. It uses the `engine` it just imported to actually talk to the database and create tables.
"""
import uvicorn

def main():
    print("Starting FastAPI app...")
    #import uvicorn
    #uvicorn.run(app, host="127.0.0.1", port=8000)

# Create tables
Base.metadata.create_all(bind=engine)

app = FastAPI(title=config.settings.PROJECT_NAME)

app.include_router(api_router, prefix="/api")

@app.get("/api/")
def root():
    return {"message": "Hello World"}

"""
@app.get("/api/health")
def health_check():
    return "Ok..Running"
"""

if __name__ == "__main__":
    main()