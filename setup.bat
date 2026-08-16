@echo off
echo ========================================
echo  AI Internship Application Agent Setup
echo ========================================
echo.

:: Copy env if missing
if not exist .env (
    copy .env.example .env
    echo [OK] Created .env from .env.example
) else (
    echo [OK] .env already exists
)

:: Install Python dependencies
echo.
echo Installing Python dependencies...
pip install -r requirements.txt
echo [OK] Python dependencies installed

:: Install frontend dependencies
echo.
echo Installing frontend dependencies...
pushd frontend
call npm install
popd
echo [OK] Frontend dependencies installed

echo.
echo ========================================
echo  Setup complete! Start the app with:
echo    Backend:  uvicorn app.main:app --reload
echo    Frontend: cd frontend ^&^& npm run dev
echo ========================================
pause
