"""Entrena la Regresión Logística seleccionada en la Evidencia 3 y guarda resultados AA4."""
from pathlib import Path
import json
import joblib
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (roc_auc_score, recall_score, precision_score, f1_score,
    accuracy_score, confusion_matrix, classification_report)

BASE = Path(__file__).resolve().parent
DATA = BASE / "data" / "clientes_telecom_limpio.csv"
MODEL_PATH = BASE / "models" / "modelo_logistico.joblib"
RESULTS = BASE / "results"
UMBRAL = 0.23
COSTO_OFERTA = 50
COSTO_PERDER = 300
NUM = ["edad","consumo_datos_mb","minutos_llamadas","recargas_mes","monto_factura","velocidad_mbps","caidas_red_mes","llamadas_soporte","satisfaccion"]
CAT = ["tipo_plan","metodo_pago","departamento"]
FEATURES = NUM + CAT

def entrenar():
    if not DATA.exists():
        raise FileNotFoundError("Ejecuta primero: python preparar_datos.py")
    df = pd.read_csv(DATA, encoding="utf-8-sig")
    train, test = df[df.particion == "train"], df[df.particion == "test"]
    X_train, y_train = train[FEATURES], train["se_fue"].astype(int)
    X_test, y_test = test[FEATURES], test["se_fue"].astype(int)
    preprocesador = ColumnTransformer([
        ("num", Pipeline([("imputar", SimpleImputer(strategy="median")), ("escalar", StandardScaler())]), NUM),
        ("cat", Pipeline([("imputar", SimpleImputer(strategy="most_frequent")), ("codificar", OneHotEncoder(handle_unknown="ignore"))]), CAT)
    ])
    modelo = Pipeline([("prep", preprocesador), ("modelo", LogisticRegression(C=0.1, max_iter=1000))])
    modelo.fit(X_train, y_train)
    probas = modelo.predict_proba(X_test)[:, 1]
    pred = (probas >= UMBRAL).astype(int)
    tn, fp, fn, tp = confusion_matrix(y_test, pred, labels=[0,1]).ravel()
    auc = roc_auc_score(y_test, probas)
    recall = recall_score(y_test, pred, zero_division=0)
    precision = precision_score(y_test, pred, zero_division=0)
    f1 = f1_score(y_test, pred, zero_division=0)
    accuracy = accuracy_score(y_test, pred)
    costo_modelo = int((fp+tp)*COSTO_OFERTA + fn*COSTO_PERDER)
    costo_no_hacer = int(y_test.sum()*COSTO_PERDER)
    costo_todos = int(len(y_test)*COSTO_OFERTA)
    metrics = {
        "modelo":"Regresión Logística", "C":0.1, "umbral":UMBRAL,
        "test_total":int(len(y_test)), "test_abandono":int(y_test.sum()),
        "auc":float(auc), "recall":float(recall), "precision":float(precision),
        "f1":float(f1), "accuracy":float(accuracy),
        "matriz_confusion":{"tn":int(tn),"fp":int(fp),"fn":int(fn),"tp":int(tp)},
        "costos":{"modelo":costo_modelo,"no_hacer_nada":costo_no_hacer,"ofertar_todos":costo_todos,
                  "ahorro_vs_no_hacer":int(costo_no_hacer-costo_modelo)},
        "supuestos_costos":{"oferta_retencion_soles":COSTO_OFERTA,"cliente_perdido_soles":COSTO_PERDER}
    }
    RESULTS.mkdir(exist_ok=True)
    MODEL_PATH.parent.mkdir(exist_ok=True)
    joblib.dump(modelo, MODEL_PATH)
    (RESULTS/"metricas.json").write_text(json.dumps(metrics, ensure_ascii=False, indent=2), encoding="utf-8")
    (RESULTS/"reporte_clasificacion.txt").write_text(classification_report(y_test,pred,zero_division=0), encoding="utf-8")
    # Explicabilidad global: coeficientes de la regresión logística.
    names = modelo.named_steps["prep"].get_feature_names_out()
    coefs = modelo.named_steps["modelo"].coef_[0]
    coef_df = pd.DataFrame({"variable":names,"coeficiente":coefs})
    coef_df["variable"] = coef_df["variable"].str.replace("num__","",regex=False).str.replace("cat__","",regex=False)
    coef_df["interpretacion"] = np.where(coef_df.coeficiente>0,"Aumenta el riesgo estimado","Reduce el riesgo estimado")
    coef_df["magnitud"] = coef_df.coeficiente.abs()
    coef_df.sort_values("magnitud",ascending=False).to_csv(RESULTS/"coeficientes_modelo.csv",index=False,encoding="utf-8-sig")
    top = coef_df.nlargest(12,"magnitud").sort_values("coeficiente")
    plt.figure(figsize=(10,6)); plt.barh(top.variable,top.coeficiente)
    plt.axvline(0,color="black",linewidth=.8); plt.title("Explicabilidad: coeficientes de Regresión Logística")
    plt.xlabel("Coeficiente (variables numéricas estandarizadas)"); plt.tight_layout()
    plt.savefig(RESULTS/"explicabilidad_coeficientes.png",dpi=160); plt.close()
    cm=np.array([[tn,fp],[fn,tp]])
    plt.figure(figsize=(5,4)); plt.imshow(cm)
    plt.title("Matriz de confusión - conjunto test"); plt.xlabel("Predicción"); plt.ylabel("Valor real")
    plt.xticks([0,1],["Activo","Abandono"]); plt.yticks([0,1],["Activo","Abandono"])
    for (i,j),v in np.ndenumerate(cm): plt.text(j,i,str(v),ha="center",va="center",fontsize=13)
    plt.tight_layout(); plt.savefig(RESULTS/"matriz_confusion.png",dpi=160); plt.close()
    print("ENTRENAMIENTO Y VALIDACIÓN FINALIZADOS")
    print(json.dumps(metrics,ensure_ascii=False,indent=2))
    print(f"Modelo guardado: {MODEL_PATH}")
    return modelo, metrics

if __name__ == "__main__":
    entrenar()
