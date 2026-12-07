# ChurnIA - Solución analítica de abandono de clientes

Proyecto académico de la Evidencia 4 de Diseño de Soluciones de Inteligencia Artificial. La solución estima la probabilidad de abandono (`se_fue`) de clientes de telecomunicaciones mediante el modelo de **Regresión Logística** seleccionado y afinado en la Evidencia 3 (C=0.1). Se conserva el umbral de decisión 0.23 y los supuestos económicos del trabajo previo.

## 1. Estructura

- `preparar_datos.py`: elimina duplicados y corrige valores fuera de rango / categorías inconsistentes.
- `inspeccionar.py`: genera el resumen de estructura, nulos, particiones y variable objetivo en `results/inspeccion_datos.json`.
- `entrenar_modelos.py`: construye el preprocesamiento, entrena la Regresión Logística, valida con la partición test, guarda métricas y gráficos de explicabilidad y matriz de confusión.
- `probar_modelo.py`: realiza una prueba rápida con cinco registros del conjunto test.
- `app.py`: aplicación Flask con panel visual, métricas, explicabilidad y formulario de predicción individual.
- `Dockerfile` y `docker-compose.yml`: despliegue reproducible en contenedor.

## 2. Ejecutar localmente en Windows

1. Instalar Python 3.11.
2. Abrir esta carpeta en Visual Studio Code o una terminal.
3. Ejecutar `ejecutar.bat`, o manualmente:

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
pip install -r requirements.txt
python preparar_datos.py
python inspeccionar.py
python entrenar_modelos.py
python probar_modelo.py
python app.py
```

4. Abrir `http://127.0.0.1:5000`.

## 3. Ejecutar con Docker

Con Docker Desktop abierto, desde esta carpeta ejecutar:

```bash
docker compose up --build
```

Luego abrir `http://localhost:5000`. Para detener: `Ctrl+C` y después `docker compose down`.

El contenedor ejecuta automáticamente preparación, inspección, entrenamiento, prueba y finalmente la aplicación web.

## 4. Explicabilidad del modelo

La aplicación presenta los coeficientes de la Regresión Logística. Un coeficiente positivo indica que, manteniendo las demás variables constantes, esa característica incrementa la puntuación de riesgo del modelo; uno negativo la reduce. Las variables numéricas se estandarizan y las categorías se interpretan respecto de su categoría de referencia. Son asociaciones del modelo, no pruebas de causalidad.

## 5. Validación

La validación se realiza sobre la partición `test` indicada en el CSV. Se reportan AUC, Recall, Precisión, F1, Exactitud y matriz de confusión. El umbral 0.23 procede del análisis de costos de la Evidencia 3. Supuestos: S/50 por oferta de retención y S/300 por cliente perdido no detectado. Los costos son estimaciones académicas basadas en esos supuestos.

Los resultados reproducidos se guardan en `results/metricas.json`, `results/reporte_clasificacion.txt`, `results/coeficientes_modelo.csv`, `results/explicabilidad_coeficientes.png` y `results/matriz_confusion.png`.

## 6. Diagrama de la solución analítica

```mermaid
flowchart TD
 A[Dataset clientes_telecom.csv] --> B[Preparar datos: limpieza y duplicados]
 B --> C[Inspección del dataset]
 C --> D[Separar train y test según particion]
 D --> E[Preprocesamiento: imputación, escalado y One-Hot]
 E --> F[Regresión Logística C=0.1]
 F --> G[Probabilidad de abandono]
 G --> H[Umbral de decisión 0.23]
 H --> I[Validación: AUC, Recall, Precisión, F1 y matriz]
 H --> J[Aplicación web Flask: riesgo de cliente]
 F --> K[Coeficientes para explicabilidad]
```

## 7. Consideraciones

- Es un prototipo académico de apoyo a decisiones, no un sistema de decisión automática.
- Una predicción expresa una probabilidad estimada y no garantiza que el cliente abandone.
- El rendimiento depende de la calidad y representatividad del dataset.
- No se ha integrado Gemini, SHAP, redes neuronales ni procesamiento de lenguaje natural porque no forman parte de la implementación de este modelo.
