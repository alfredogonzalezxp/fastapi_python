@echo off
echo Starting FastAPI app...
REM Using python -m to ensure path is correct or directly calling uvicorn with module path
call .\venv\Scripts\activate
python run.py
pause
