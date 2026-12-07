"""Inspección exploratoria resumida del dataset preparado."""
from pathlib import Path
import json
import pandas as pd

BASE = Path(__file__).resolve().parent
DATA = BASE / "data" / "clientes_telecom_limpio.csv"
OUT = BASE / "results" / "inspeccion_datos.json"

def inspeccionar():
    if not DATA.exists():
        raise FileNotFoundError("Ejecuta primero: python preparar_datos.py")
    df = pd.read_csv(DATA, encoding="utf-8-sig")
    resumen = {
        "filas": int(len(df)), "columnas": int(len(df.columns)),
        "columnas_dataset": list(df.columns),
        "nulos_por_columna": {k:int(v) for k,v in df.isna().sum().items()},
        "distribucion_objetivo": {str(k):int(v) for k,v in df["se_fue"].value_counts().sort_index().items()},
        "particiones": {str(k):int(v) for k,v in df["particion"].value_counts().items()},
        "tasa_abandono_pct": round(float(df["se_fue"].mean()*100),2),
        "planes": {str(k):int(v) for k,v in df["tipo_plan"].value_counts().items()},
        "departamentos_principales": {str(k):int(v) for k,v in df["departamento"].value_counts().head(10).items()},
        "estadisticas_numericas": df.select_dtypes(include="number").describe().round(2).to_dict()
    }
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(json.dumps(resumen, ensure_ascii=False, indent=2), encoding="utf-8")
    print("INSPECCIÓN DEL DATASET")
    print(f"Registros: {len(df)} | Columnas: {len(df.columns)}")
    print("Distribución de se_fue:", resumen["distribucion_objetivo"])
    print(f"Tasa de abandono: {resumen['tasa_abandono_pct']}%")
    print(f"Reporte guardado en: {OUT}")
    return resumen

if __name__ == "__main__":
    inspeccionar()
