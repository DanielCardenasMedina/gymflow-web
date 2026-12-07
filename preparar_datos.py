"""Limpieza y preparación del dataset para ChurnIA."""
from pathlib import Path
import pandas as pd
import numpy as np

BASE = Path(__file__).resolve().parent
ORIGEN = BASE / "data" / "clientes_telecom.csv"
SALIDA = BASE / "data" / "clientes_telecom_limpio.csv"

def preparar_datos():
    if not ORIGEN.exists():
        raise FileNotFoundError(f"No se encontró el dataset: {ORIGEN}")
    df = pd.read_csv(ORIGEN, encoding="utf-8-sig")
    filas_iniciales = len(df)
    df = df.drop_duplicates(subset="id_cliente").copy()
    df.loc[(df["edad"] < 14) | (df["edad"] > 100), "edad"] = np.nan
    df.loc[(df["monto_factura"] < 0) | (df["monto_factura"] > 1000), "monto_factura"] = np.nan
    df["tipo_plan"] = (df["tipo_plan"].astype(str).str.lower().str.replace("-", "", regex=False)
        .replace({"prepago": "Prepago", "postpago ilimitado": "Postpago Ilimitado", "postpago básico": "Postpago Básico"}))
    df["departamento"] = df["departamento"].astype(str).str.strip().str.title().replace({"Cuzco": "Cusco"})
    df.to_csv(SALIDA, index=False, encoding="utf-8-sig")
    print("=" * 58)
    print("PREPARACIÓN DE DATOS FINALIZADA")
    print(f"Filas originales: {filas_iniciales}")
    print(f"Filas después de quitar duplicados: {len(df)}")
    print(f"Duplicados eliminados: {filas_iniciales-len(df)}")
    print(f"Archivo generado: {SALIDA}")
    return df

if __name__ == "__main__":
    preparar_datos()
