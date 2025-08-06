@echo off
echo Installing RAG Chatbot Dependencies...
echo.

echo Installing Python dependencies...
cd backend
pip install -r requirements.txt
cd ..

echo.
echo Installing Node.js dependencies...
cd frontend
npm install
cd ..

echo.
echo Installation complete!
echo.
echo To start the application, run: start.bat
echo.
pause

