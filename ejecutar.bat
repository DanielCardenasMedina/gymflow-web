@echo off
cd /d %~dp0
python -m venv .venv
call .venv\Scripts\activate
python -m pip install --upgrade pip
pip install -r requirements.txt
python preparar_datos.py
python inspeccionar.py
python entrenar_modelos.py
python probar_modelo.py
python app.py
pause
