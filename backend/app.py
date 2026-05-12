from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import joblib
import numpy as np
import os

app = Flask(__name__, static_folder='../frontend')
CORS(app)

# ── Load Models ──
BASE_DIR   = os.path.dirname(__file__)
MODELS_DIR = os.path.join(BASE_DIR, 'models')

model  = joblib.load(os.path.join(MODELS_DIR, 'best_model.pkl'))
scaler = joblib.load(os.path.join(MODELS_DIR, 'scaler.pkl'))

print(f"✅ Model type: {type(model)}")

with open(os.path.join(MODELS_DIR, 'best_model_name.txt'), 'r') as f:
    model_name = f.read().strip()

print(f"✅ Model name: {model_name}")

# ── Serve Frontend ──
@app.route('/')
def home():
    return send_from_directory('../frontend', 'index.html')

@app.route('/<path:filename>')
def static_files(filename):
    return send_from_directory('../frontend', filename)

# ── Categorical Encoding Maps ──
GENDER_MAP          = {'Female': 0, 'Male': 1}
CHEST_PAIN_MAP      = {'Asymptomatic': 0, 'Atypical Angina': 1, 'Non-Anginal Pain': 2, 'Typical Angina': 3}
RESTING_ECG_MAP     = {'Left Ventricular Hypertrophy': 0, 'Normal': 1, 'ST-T Wave Abnormality': 2}
EXERCISE_ANGINA_MAP = {'No': 0, 'Yes': 1}
SLOPE_MAP           = {'Downsloping': 0, 'Flat': 1, 'Upsloping': 2}
THAL_MAP            = {'Fixed Defect': 0, 'Normal': 1, 'Reversible Defect': 2}


def preprocess(data):
    features = [
        int(data['age']),
        GENDER_MAP[data['gender']],
        CHEST_PAIN_MAP[data['chest_pain_type']],
        int(data['resting_bp']),
        int(data['cholesterol']),
        int(data['fasting_blood_sugar']),
        RESTING_ECG_MAP[data['resting_ecg']],
        int(data['max_heart_rate']),
        EXERCISE_ANGINA_MAP[data['exercise_angina']],
        float(data['oldpeak']),
        SLOPE_MAP[data['slope']],
        THAL_MAP[data['thal']],
    ]
    return np.array(features).reshape(1, -1)


@app.route('/predict', methods=['POST'])
def predict():
    try:
        data     = request.get_json()
        features = preprocess(data)

        if 'Logistic' in model_name:
            features = scaler.transform(features)

        prediction  = int(model.predict(features)[0])
        probability = float(model.predict_proba(features)[0][1])

        return jsonify({
            'prediction':  prediction,
            'probability': round(probability * 100, 2),
            'result':      'Heart Disease Detected' if prediction == 1 else 'No Heart Disease',
            'model_used':  model_name,
            'risk_level':  'High' if probability >= 0.7 else 'Medium' if probability >= 0.4 else 'Low'
        })

    except Exception as e:
        return jsonify({'error': str(e)}), 400


@app.route('/health', methods=['GET'])
def health():
    return jsonify({'status': 'ok', 'model': model_name})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=7860)