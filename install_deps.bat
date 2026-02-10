@echo off
echo Installing dependencies with increased timeout...
pip install --default-timeout=100 --no-cache-dir flask flask-sqlalchemy flask-login flask-bcrypt python-dotenv flask-wtf
echo Installation complete.
pause
