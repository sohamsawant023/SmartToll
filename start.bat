@echo off
echo Starting SmartToll AI Production Environment...

echo Starting Backend...
start cmd /k "cd %~dp0 && python run_server.py"

echo Starting Frontend...
start cmd /k "cd %~dp0\frontend && npm run dev"

echo SmartToll AI is starting up!
echo Backend: http://localhost:8000
echo Frontend: http://localhost:5173
