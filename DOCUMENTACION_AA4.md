# Evidencia 4 - Presentación de la solución analítica

## 1. Componente de explicabilidad del modelo

Se utiliza la Regresión Logística seleccionada en la Evidencia 3. Para explicar su comportamiento se muestran los coeficientes aprendidos por el modelo. Los coeficientes positivos se relacionan con un aumento del riesgo estimado de abandono y los negativos con una reducción, manteniendo las demás variables constantes. En las variables numéricas se aplicó estandarización; las variables categóricas se codificaron mediante One-Hot Encoding y se comparan con una categoría de referencia. Esta explicación permite conocer qué características pesan en la estimación, pero no demuestra causalidad.

El gráfico `results/explicabilidad_coeficientes.png` y la tabla `results/coeficientes_modelo.csv` muestran las variables con mayor magnitud de coeficiente.

## 2. Diagrama de la solución analítica

El proceso inicia con el archivo `clientes_telecom.csv`. Luego se eliminan registros duplicados y se corrigen valores inválidos. Se inspecciona la información y se conserva la partición train/test definida en el dataset. El pipeline imputa valores faltantes, estandariza variables numéricas y codifica las categóricas. Después se entrena la Regresión Logística afinada (C=0.1), se obtiene una probabilidad y se aplica el umbral 0.23. Finalmente, el sistema presenta la predicción y las métricas de validación en una aplicación web desarrollada con Flask.

## 3. Validación de la solución analítica

La evaluación utiliza el conjunto test separado del entrenamiento. Se reportan AUC, Recall, Precisión, F1-score y Exactitud, además de la matriz de confusión. También se comparan tres escenarios de costo: no realizar acciones, ofrecer retención a todos los clientes y actuar según el umbral del modelo. Los costos son estimaciones que utilizan los supuestos del proyecto: S/50 por oferta y S/300 por cliente perdido no detectado.

Los valores concretos se generan al ejecutar `python entrenar_modelos.py` y se almacenan en `results/metricas.json`. La interfaz web consulta estos mismos resultados; no se deben copiar métricas de otro proyecto.

## Anexos

- Repositorio: entregar el enlace al repositorio Git donde se publique esta carpeta.
- Documentación: `README.md` y este documento.
- Reporte de inspección de datos: `results/inspeccion_datos.json`.
- Evidencias gráficas: `results/explicabilidad_coeficientes.png` y `results/matriz_confusion.png`.

## Reflexión individual (completar con experiencia propia)

1. Al iniciar el proyecto, no conocía suficientemente cómo empaquetar el modelo para utilizarlo desde una aplicación web y cómo explicar sus predicciones.
2. Para superar esa dificultad, revisé la estructura del proyecto, separé las tareas en archivos Python, consulté la documentación de las librerías y probé el flujo de preparación, entrenamiento y predicción.
3. La dificultad se superó al ejecutar los módulos por separado y comprobar la predicción desde la interfaz. Una acción útil fue probar cada etapa antes de integrarla. Una acción poco útil fue intentar ejecutar toda la aplicación antes de verificar que el modelo y sus archivos estuvieran generados.
4. Metas de aprendizaje: (a) profundizar en técnicas de explicabilidad local, estudiando e implementando una técnica compatible con el modelo; (b) mejorar el despliegue de aplicaciones de Machine Learning, practicando Docker y documentación de APIs.

> Ajusta la reflexión individual para que describa lo que realmente hiciste y aprendiste.
