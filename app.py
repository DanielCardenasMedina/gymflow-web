from pathlib import Path
import json
import joblib
import pandas as pd
from flask import Flask, render_template, request, jsonify
from preparar_datos import preparar_datos
from entrenar_modelos import FEATURES, NUM, CAT, DATA, MODEL_PATH, RESULTS, UMBRAL, entrenar

BASE = Path(__file__).resolve().parent
app = Flask(__name__)

def cargar_recursos():
    if not DATA.exists(): preparar_datos()
    if not MODEL_PATH.exists() or not (RESULTS/"metricas.json").exists(): entrenar()
    modelo = joblib.load(MODEL_PATH)
    df = pd.read_csv(DATA, encoding="utf-8-sig")
    metrics = json.loads((RESULTS/"metricas.json").read_text(encoding="utf-8"))
    return modelo, df, metrics

modelo, df, metrics = cargar_recursos()
TOTAL = len(df); ABANDONO = int(df.se_fue.sum()); ACTIVOS = TOTAL-ABANDONO
TASA = ABANDONO/TOTAL*100 if TOTAL else 0
coef_df = pd.read_csv(RESULTS/"coeficientes_modelo.csv")
coef_data = coef_df.reindex(coef_df.magnitud.abs().sort_values(ascending=False).index).head(12).to_dict(orient="records")

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/api/dashboard')
def dashboard():
    cm=metrics['matriz_confusion']; costs=metrics['costos']
    return jsonify({'total':TOTAL,'abandono':ABANDONO,'activos':ACTIVOS,'tasa':TASA,
      'auc':metrics['auc'],'recall':metrics['recall'],'precision':metrics['precision'],'f1':metrics['f1'],'accuracy':metrics['accuracy'],
      'umbral':UMBRAL,'tn':cm['tn'],'fp':cm['fp'],'fn':cm['fn'],'tp':cm['tp'],
      'costo':costs['modelo'],'costo_no_hacer':costs['no_hacer_nada'],'costo_todos':costs['ofertar_todos'],
      'test_total':metrics['test_total'],'test_abandono':metrics['test_abandono'],'coeficientes':coef_data,
      'planes':df['tipo_plan'].value_counts().to_dict(),'departamentos':df['departamento'].value_counts().head(7).to_dict()})

@app.route('/api/predecir', methods=['POST'])
def predict():
    try:
        data=request.get_json(force=True); row={}
        for c in NUM:
            v=data.get(c)
            if v is None or str(v).strip()=='': return jsonify({'error':f'Completa el campo {c.replace("_"," ")}.'}),400
            row[c]=float(v)
        for c in CAT:
            v=data.get(c)
            if not v: return jsonify({'error':f'Selecciona {c.replace("_"," ")}.'}),400
            row[c]=str(v)
        x=pd.DataFrame([row],columns=FEATURES); p=float(modelo.predict_proba(x)[0,1]); risk=p>=UMBRAL
        return jsonify({'probabilidad':p,'riesgo':bool(risk),'umbral':UMBRAL,
          'mensaje':'Cliente con riesgo de abandono' if risk else 'No se detecta riesgo alto con el umbral actual'})
    except (ValueError, TypeError) as e:
        return jsonify({'error':f'Revisa los datos ingresados: {e}'}),400
    except Exception as e:
        app.logger.exception('Error en predicción')
        return jsonify({'error':'No se pudo realizar la predicción. Revisa los datos.'}),400

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=False)
