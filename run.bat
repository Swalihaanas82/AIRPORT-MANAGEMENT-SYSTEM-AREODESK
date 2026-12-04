@echo off
if not exist .venv (
  py -m venv .venv
)
call .venv\\Scripts\\activate
pip install -r requirements.txt
echo.
echo Make sure MySQL is running, schema.sql has been imported, and .env is configured.
python app.py
pause
