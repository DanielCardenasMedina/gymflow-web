"""Prueba rápida del modelo entrenado y validación de una predicción individual."""
from pathlib import Path
import joblib
import pandas as pd
from entrenar_modelos import FEATURES, DATA, MODEL_PATH, UMBRAL

def probar():
    if not MODEL_PATH.exists():
        raise FileNotFoundError("Ejecuta primero: python entrenar_modelos.py")
    df = pd.read_csv(DATA, encoding="utf-8-sig")
    muestra = df[df.particion == "test"].head(5)
    modelo = joblib.load(MODEL_PATH)
    probabilidades = modelo.predict_proba(muestra[FEATURES])[:,1]
    print("PRUEBA DEL MODELO (5 registros de test)")
    for i, (_, fila) in enumerate(muestra.iterrows()):
        pred = int(probabilidades[i] >= UMBRAL)
        print(f"Cliente {fila['id_cliente']}: probabilidad={probabilidades[i]:.3f} | predicción={pred} | real={int(fila['se_fue'])}")
    print("Prueba finalizada correctamente.")

if __name__ == "__main__":
    probar()
