from pathlib import Path
import numpy as np
import pandas as pd
from flask import Flask, render_template, request, jsonify
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score, recall_score, precision_score, f1_score, confusion_matrix, accuracy_score

BASE = Path(__file__).resolve().parent
DATA = BASE / 'data' / 'clientes_telecom.csv'
UMBRAL = 0.23
app = Flask(__name__)

NUM = ['edad','consumo_datos_mb','minutos_llamadas','recargas_mes','monto_factura','velocidad_mbps','caidas_red_mes','llamadas_soporte','satisfaccion']
CAT = ['tipo_plan','metodo_pago','departamento']
COLS = NUM + CAT

# Se replica la limpieza descrita en la Evidencia 3.
df = pd.read_csv(DATA, encoding='utf-8-sig').drop_duplicates(subset='id_cliente').copy()
df.loc[(df.edad < 14) | (df.edad > 100), 'edad'] = np.nan
df.loc[(df.monto_factura < 0) | (df.monto_factura > 1000), 'monto_factura'] = np.nan
df['tipo_plan'] = (df['tipo_plan'].str.lower().str.replace('-', '', regex=False)
                   .replace({'prepago':'Prepago','postpago ilimitado':'Postpago Ilimitado','postpago básico':'Postpago Básico'}))
df['departamento'] = df['departamento'].str.strip().str.title().replace({'Cuzco':'Cusco'})
train = df[df.particion == 'train']
test = df[df.particion == 'test']
X_train, y_train = train[COLS], train['se_fue'].astype(int)
X_test, y_test = test[COLS], test['se_fue'].astype(int)

prep = ColumnTransformer([
    ('num', Pipeline([('imp', SimpleImputer(strategy='median')), ('esc', StandardScaler())]), NUM),
    ('cat', Pipeline([('imp', SimpleImputer(strategy='most_frequent')), ('oh', OneHotEncoder(handle_unknown='ignore'))]), CAT)
])
# Regresión logística afinada en la Evidencia 3: C=0.1.
modelo = Pipeline([('prep', prep), ('modelo', LogisticRegression(C=0.1, max_iter=1000))])
modelo.fit(X_train, y_train)
probas = modelo.predict_proba(X_test)[:,1]
preds = (probas >= UMBRAL).astype(int)
tn, fp, fn, tp = confusion_matrix(y_test, preds).ravel()
auc = roc_auc_score(y_test, probas)
recall = recall_score(y_test, preds)
precision = precision_score(y_test, preds, zero_division=0)
f1 = f1_score(y_test, preds)
accuracy = accuracy_score(y_test, preds)
costo = (fp + tp) * 50 + fn * 300
n_pos = int(y_test.sum())
costo_no_hacer = n_pos * 300
costo_todos = len(y_test) * 50

# Coeficientes: numéricas estandarizadas y categorías respecto a su categoría base.
feature_names = modelo.named_steps['prep'].get_feature_names_out()
coefs = modelo.named_steps['modelo'].coef_[0]
coef_data = []
for name, value in zip(feature_names, coefs):
    label = name.replace('num__','').replace('cat__','').replace('_',' ')
    coef_data.append({'variable': label, 'coeficiente': float(value), 'impacto': 'Aumenta riesgo' if value > 0 else 'Reduce riesgo'})
coef_data = sorted(coef_data, key=lambda x: abs(x['coeficiente']), reverse=True)[:12]

# Indicadores y resúmenes derivados del conjunto completo limpio.
TOTAL = len(df)
ABANDONO = int(df.se_fue.sum())
ACTIVOS = TOTAL - ABANDONO
TASA = ABANDONO / TOTAL * 100

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/api/dashboard')
def dashboard():
    return jsonify({'total':TOTAL,'abandono':ABANDONO,'activos':ACTIVOS,'tasa':TASA,
      'auc':auc,'recall':recall,'precision':precision,'f1':f1,'accuracy':accuracy,
      'umbral':UMBRAL,'tn':int(tn),'fp':int(fp),'fn':int(fn),'tp':int(tp),
      'costo':int(costo),'costo_no_hacer':int(costo_no_hacer),'costo_todos':int(costo_todos),
      'test_total':len(y_test),'test_abandono':n_pos,'coeficientes':coef_data,
      'planes':df['tipo_plan'].value_counts().to_dict(),
      'departamentos':df['departamento'].value_counts().head(7).to_dict()})

@app.route('/api/predecir', methods=['POST'])
def predict():
    try:
        data = request.get_json(force=True)
        row = {}
        for c in NUM:
            v = data.get(c)
            if v is None or str(v).strip() == '':
                return jsonify({'error': f'Completa el campo {c.replace("_", " ")}.'}), 400
            row[c] = float(v)
        for c in CAT:
            v = data.get(c)
            if not v:
                return jsonify({'error': f'Selecciona {c.replace("_", " ")}.'}), 400
            row[c] = str(v)
        x = pd.DataFrame([row], columns=COLS)
        p = float(modelo.predict_proba(x)[0,1])
        risk = p >= UMBRAL
        return jsonify({'probabilidad':p,'riesgo':bool(risk),'umbral':UMBRAL,
          'mensaje':'Cliente con riesgo de abandono' if risk else 'No se detecta riesgo alto con el umbral actual'})
    except Exception as e:
        return jsonify({'error':str(e)}), 400

if __name__ == '__main__':
    print(f'Modelo listo | AUC test={auc:.3f} | umbral={UMBRAL:.2f}')
    app.run(debug=True)
