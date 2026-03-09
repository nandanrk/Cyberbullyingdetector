"""
Flask API for serving ML model predictions
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import numpy as np
import joblib
import tensorflow as tf
from tensorflow import keras
import os
import re
import sys

# Add src directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from config import *
from data_preprocessing import DataPreprocessor

# ---------------------------------------------------------------------------
# Keyword-based safety net
# These patterns catch explicit threats and slurs that ML models may miss when
# preprocessing strips contractions (e.g. "I'll" → "ill" → stopword removed).
# The safety net can ONLY upgrade a prediction to bullying; never downgrade.
# ---------------------------------------------------------------------------
_THREAT_PATTERNS = [
    # Direct violence / death threats
    r'\bkill\s+you\b', r'\bkill\s+(your|him|her|them|u)\b',
    r'\bmurder\s+you\b', r'\bwanna\s+kill\b', r'\bgonna\s+kill\b',
    r'\bwant\s+to\s+kill\b', r'\bgoing\s+to\s+kill\b',
    r'\bshoot\s+you\b', r'\bstab\s+you\b', r'\bbeat\s+you\b',
    r'\bhurt\s+you\b', r'\bwish\s+you\s+(were\s+dead|death)\b',
    r'\bhope\s+you\s+die\b', r'\bdie\b.*\byou\b', r'\byou.*\bdie\b',
    r'\bgo\s+kill\s+yourself\b', r'\bkys\b',
    # Severe harassment / threats
    r'\bdestroyy?\s+you\b', r'\brussh\s+you\b',
    r'\bi.ll\s+(kill|murder|hurt|destroy)\b',  # handles mangled contractions
]
_THREAT_RE = re.compile('|'.join(_THREAT_PATTERNS), re.IGNORECASE)

# Slurs and hate-speech triggers (kept minimal — extend as needed)
_SLUR_PATTERNS = [
    r'\bn[i\*][g\*]{2}[e\*]?r\b',  # common racial slur (obfuscated for safety)
    r'\bf[a\*][g\*]{2}[o\*]?t\b',
    r'\bwhore\b', r'\bslut\b', r'\bcunt\b', r'\bbitc+h\b',
]
_SLUR_RE = re.compile('|'.join(_SLUR_PATTERNS), re.IGNORECASE)


def keyword_safety_net(original_text):
    """
    Fast rule-based check on the ORIGINAL (un-preprocessed) text.
    Returns a dict with override fields if a threat/slur is found, else None.
    """
    text = original_text or ''
    if _THREAT_RE.search(text):
        return {
            'is_bullying': True,
            'confidence': max,   # will be replaced below
            'offense_type': 'attack',
            'severity': 'high',
            'keyword_triggered': True,
        }
    if _SLUR_RE.search(text):
        return {
            'is_bullying': True,
            'confidence': max,
            'offense_type': 'hate_speech',
            'severity': 'high',
            'keyword_triggered': True,
        }
    return None

app = Flask(__name__)
CORS(app)  # Enable CORS for all routes

# Global variables for models and vectorizers
traditional_models = {}
dl_models = {}
tfidf_vectorizer = None
tokenizer = None
preprocessor = None

# Label mappings — must match feature_extraction.py
offense_mapping = {
    0: 'none', 1: 'aggression', 2: 'attack',
    3: 'harassment', 4: 'hate_speech', 5: 'toxicity', 6: 'discrimination'
}
severity_mapping = {0: 'none', 1: 'low', 2: 'medium', 3: 'high'}


def load_all_models():
    """Load all trained models and vectorizers"""
    global traditional_models, dl_models, tfidf_vectorizer, tokenizer, preprocessor
    
    print("Loading models and vectorizers...")
    
    # Initialize preprocessor
    preprocessor = DataPreprocessor()
    
    # Load TF-IDF vectorizer
    tfidf_path = os.path.join(MODELS_DIR, 'tfidf_vectorizer.pkl')
    if os.path.exists(tfidf_path):
        tfidf_vectorizer = joblib.load(tfidf_path)
        print("✓ TF-IDF vectorizer loaded")
    
    # Load tokenizer
    tokenizer_path = os.path.join(MODELS_DIR, 'tokenizer.pkl')
    if os.path.exists(tokenizer_path):
        tokenizer = joblib.load(tokenizer_path)
        print("✓ Tokenizer loaded")
    
    # Load traditional models
    model_names = ['naive_bayes', 'svm_linear', 'svm_rbf']
    for model_name in model_names:
        model_path = os.path.join(MODELS_DIR, f'{model_name}.pkl')
        if os.path.exists(model_path):
            traditional_models[model_name] = joblib.load(model_path)
            print(f"✓ {model_name} loaded")
    
    # Load deep learning models
    dl_model_names = ['cnn', 'dnn']
    for model_name in dl_model_names:
        model_path = os.path.join(MODELS_DIR, f'{model_name}_final.keras')
        if os.path.exists(model_path):
            dl_models[model_name] = keras.models.load_model(model_path)
            print(f"✓ {model_name} loaded")
    
    print(f"\nModels loaded: {len(traditional_models) + len(dl_models)} total")


def preprocess_text(text):
    """Preprocess input text"""
    return preprocessor.preprocess_text(text)


def get_traditional_predictions(text):
    """Get predictions from traditional ML models"""
    if not tfidf_vectorizer:
        return {}
    
    # Transform text
    X = tfidf_vectorizer.transform([text])
    
    predictions = {}
    for model_name, model in traditional_models.items():
        try:
            # Get prediction — flatten to scalar safely
            pred_raw = model.predict(X)[0]
            pred = int(np.array(pred_raw).flat[0])

            # Get probability if available
            prob = None
            if hasattr(model, 'predict_proba'):
                prob_raw = model.predict_proba(X)[0]
                prob = float(prob_raw[1]) if len(prob_raw) > 1 else float(prob_raw[0])

            predictions[model_name] = {
                'is_bullying': bool(pred),
                'confidence': prob if prob is not None else (1.0 if pred else 0.0)
            }
        except Exception as e:
            predictions[model_name] = {'is_bullying': False, 'confidence': 0.0, 'error': str(e)}

    return predictions


def get_dl_predictions(text):
    """Get predictions from deep learning models"""
    if not tokenizer:
        return {}
    
    from tensorflow.keras.preprocessing.sequence import pad_sequences
    
    # Transform text
    seq = tokenizer.texts_to_sequences([text])
    X = pad_sequences(seq, maxlen=MAX_LEN_SEQUENCES, padding='post', truncating='post')
    
    predictions = {}
    for model_name, model in dl_models.items():
        try:
            preds = model.predict(X, verbose=0)

            # binary output is shape (1,1) or (1,) — use flat[0] to be safe
            binary_pred = float(np.array(preds[0]).flat[0])
            offense_pred = int(np.argmax(preds[1][0]))
            severity_pred = int(np.argmax(preds[2][0]))

            predictions[model_name] = {
                'is_bullying': bool(binary_pred > 0.5),
                'confidence': round(binary_pred, 4),
                'offense_type': offense_mapping.get(offense_pred, 'unknown'),
                'severity': severity_mapping.get(severity_pred, 'unknown')
            }
        except Exception as e:
            predictions[model_name] = {'is_bullying': False, 'confidence': 0.0, 'error': str(e)}

    return predictions


def ensemble_predictions(traditional_preds, dl_preds):
    """Combine predictions from all models using confidence-weighted voting"""
    all_confs = []

    # Collect confidence scores (probability of bullying)
    for model_preds in traditional_preds.values():
        conf = model_preds.get('confidence', 0.5)
        all_confs.append(conf)

    for model_preds in dl_preds.values():
        conf = model_preds.get('confidence', 0.5)
        all_confs.append(conf)

    # Average confidence across all models
    avg_conf = sum(all_confs) / len(all_confs) if all_confs else 0.0
    is_bullying = avg_conf > 0.5
    confidence = round(avg_conf, 4)

    # Pick offense_type and severity from the DL model most confident about bullying
    offense_type = 'none'
    severity = 'none'

    if dl_preds:
        # Sort by confidence descending, pick the most bullying-confident DL model
        best_dl = max(dl_preds.values(), key=lambda p: p.get('confidence', 0))
        offense_type = best_dl.get('offense_type', 'none')
        severity = best_dl.get('severity', 'none')
    
    # ── Smart fallback ──────────────────────────────────────────────────────
    # If bullying is detected but offense/severity are still 'none',
    # use keyword hints so the UI is always meaningful.
    if is_bullying and offense_type == 'none':
        offense_type = 'toxicity'   # safest catch-all for flagged content
    if is_bullying and severity == 'none':
        # Clamp to at least 'low' when we know it's bullying
        severity = 'low'

    return {
        'is_bullying': is_bullying,
        'confidence': confidence,
        'offense_type': offense_type,
        'severity': severity
    }


@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'models_loaded': {
            'traditional': len(traditional_models),
            'deep_learning': len(dl_models)
        }
    })


@app.route('/predict', methods=['POST'])
def predict():
    """Prediction endpoint"""
    try:
        # Get input text
        data = request.get_json()
        
        if not data or 'text' not in data:
            return jsonify({'error': 'No text provided'}), 400
        
        text = data['text']
        
        if not text or len(text.strip()) == 0:
            return jsonify({'error': 'Empty text provided'}), 400

        # ── Step 1: Keyword safety net on ORIGINAL text ─────────────────────
        # Run BEFORE preprocessing so contractions / punctuation are intact.
        kw_override = keyword_safety_net(text)

        # ── Step 2: ML model predictions ────────────────────────────────────
        # Preprocess text
        cleaned_text = preprocess_text(text)
        
        if not cleaned_text and kw_override is None:
            return jsonify({
                'original_text': text,
                'is_bullying': False,
                'confidence': 0.0,
                'offense_type': 'none',
                'severity': 'low',
                'message': 'Text is too short or contains no meaningful content'
            })

        # Get predictions from all models (only when cleaned text is available)
        traditional_preds = {}
        dl_preds = {}
        ensemble = {'is_bullying': False, 'confidence': 0.0,
                    'offense_type': 'none', 'severity': 'none'}

        if cleaned_text:
            traditional_preds = get_traditional_predictions(cleaned_text)
            dl_preds = get_dl_predictions(cleaned_text)
            ensemble = ensemble_predictions(traditional_preds, dl_preds)
        
        # ── Step 3: Merge — keyword override wins if it flags bullying ───────
        if kw_override is not None:
            # Safety net confidence = max of its floor (0.92) and model confidence
            kw_conf = max(0.92, ensemble['confidence'])
            ensemble['is_bullying'] = True
            ensemble['confidence'] = round(kw_conf, 4)
            # Only override offense/severity when the model didn't find something worse
            if ensemble.get('offense_type', 'none') == 'none':
                ensemble['offense_type'] = kw_override['offense_type']
            if ensemble.get('severity', 'none') in ('none', 'low'):
                ensemble['severity'] = kw_override['severity']

        # Prepare response — flat format for easy Node.js consumption
        response = {
            'original_text': text,
            'cleaned_text': cleaned_text,
            'is_bullying': ensemble['is_bullying'],
            'confidence': round(ensemble['confidence'], 4),
            'offense_type': ensemble['offense_type'],
            'severity': ensemble['severity'],
            'keyword_triggered': kw_override is not None,
            'ensemble_prediction': ensemble,
            'individual_predictions': {
                'traditional_models': traditional_preds,
                'deep_learning_models': dl_preds
            }
        }

        return jsonify(response)
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/models', methods=['GET'])
def list_models():
    """List all loaded models"""
    return jsonify({
        'traditional_models': list(traditional_models.keys()),
        'deep_learning_models': list(dl_models.keys()),
        'total': len(traditional_models) + len(dl_models)
    })


if __name__ == '__main__':
    # Load models on startup
    load_all_models()
    
    # Run Flask app
    print("\n" + "="*50)
    print("ML API Server Starting...")
    print("="*50)
    app.run(host='0.0.0.0', port=5000, debug=True)
