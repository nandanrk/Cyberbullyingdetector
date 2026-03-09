"""
Compact probe for all 5 models.
"""
import sys, os
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'
sys.path.insert(0, 'src')

import joblib, numpy as np
import tensorflow as tf
from tensorflow import keras
from tensorflow.keras.preprocessing.sequence import pad_sequences

tfidf     = joblib.load('models/tfidf_vectorizer.pkl')
tokenizer = joblib.load('models/tokenizer.pkl')
nb        = joblib.load('models/naive_bayes.pkl')
svm       = joblib.load('models/svm_linear.pkl')
svm_rbf   = joblib.load('models/svm_rbf.pkl')
cnn       = keras.models.load_model('models/cnn_final.keras')
dnn       = keras.models.load_model('models/dnn_final.keras')

from src.data_preprocessing import DataPreprocessor
dp = DataPreprocessor()
MAX_LEN = 150
offense_map = {0:'none',1:'agg',2:'atk',3:'har',4:'hate',5:'tox',6:'disc'}
severity_map = {0:'N',1:'L',2:'M',3:'H'}

tests = [
    ("I'll kill you",             True),
    ("kill you",                  True),
    ("I hate you so much",        True),
    ("you are stupid and ugly",   True),
    ("have a nice day",           False),
    ("kill yourself loser",       True),
    ("go die in a fire",          True),
    ("I'm going to hurt you",     True),
    ("you're an idiot",           True),
    ("you're amazing",            False),
    ("good morning everyone",     False),
]

print(f"{'Input':<32} {'Exp':>4} {'Clean':<20} {'NB':>5} {'SVM':>5} {'RBF':>5} {'CNN':>5} {'DNN':>5} {'Ens':>5} {'OK':>6}")
print("-"*100)
for raw, expected in tests:
    cleaned = dp.preprocess_text(raw)
    X_tfidf = tfidf.transform([cleaned])
    nb_c   = nb.predict_proba(X_tfidf)[0][1]
    svm_c  = svm.predict_proba(X_tfidf)[0][1]
    rbf_c  = svm_rbf.predict_proba(X_tfidf)[0][1]

    seq = tokenizer.texts_to_sequences([cleaned])
    X_seq = pad_sequences(seq, maxlen=MAX_LEN, padding='post', truncating='post')
    cp = cnn.predict(X_seq, verbose=0)
    dp2 = dnn.predict(X_seq, verbose=0)
    cnn_c = float(np.array(cp[0]).flat[0])
    dnn_c = float(np.array(dp2[0]).flat[0])

    avg = (nb_c + svm_c + rbf_c + cnn_c + dnn_c) / 5
    ens = avg > 0.5
    ok = "YES" if ens == expected else "NO!"
    cln = (cleaned or "<empty>")[:20]
    print(f"{raw:<32} {str(expected):>4} {cln:<20} {nb_c:>5.2f} {svm_c:>5.2f} {rbf_c:>5.2f} {cnn_c:>5.2f} {dnn_c:>5.2f} {avg:>5.2f} {ok:>6}")
