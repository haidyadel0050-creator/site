@echo off
echo Starting Setup...

pip install flask flask-sqlalchemy flask-login flask-bcrypt python-dotenv flask-wtf

echo Running Application...
python app.py
