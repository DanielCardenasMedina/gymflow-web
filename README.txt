PROYECTO: CHURN IA - PREDICCIÓN DE ABANDONO DE CLIENTES

1. Instalar Python 3.10 o superior.
2. Abrir una terminal dentro de la carpeta ChurnIA.
3. Instalar dependencias:
   pip install -r requirements.txt
4. Ejecutar la aplicación:
   python app.py
5. Abrir en el navegador:
   http://127.0.0.1:5000

La aplicación utiliza el dataset clientes_telecom.csv incluido en data/.
El modelo implementado es Regresión Logística con C=0.1 y umbral de decisión 0.23,
según el trabajo de Evidencia 3. La sección de validación informa métricas calculadas
sobre la partición test. El formulario realiza predicciones individuales de demostración.

Nota académica: la probabilidad de abandono es una estimación del modelo, no una certeza.
El umbral y los costos (S/50 por oferta y S/300 por cliente perdido) son supuestos del proyecto.
