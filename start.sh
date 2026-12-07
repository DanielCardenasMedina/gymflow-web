#!/bin/sh
set -e
python preparar_datos.py
python inspeccionar.py
python entrenar_modelos.py
python probar_modelo.py
exec python app.py
