"""
Configuration file for ML models and training parameters
"""

import os

# Paths
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, '..', 'data')
MODELS_DIR = os.path.join(BASE_DIR, '..', 'models')

# Dataset configuration (combined from all sources)
DATASET_PATH = os.path.join(DATA_DIR, 'cyberbullying_combined.csv')
TEXT_COLUMN = 'text'
LABEL_COLUMN = 'is_bullying'
OFFENSE_COLUMN = 'offense_type'
SEVERITY_COLUMN = 'severity'

# Preprocessing parameters
MAX_FEATURES_TFIDF = 10000
MAX_LEN_SEQUENCES = 150  # For deep learning models
EMBEDDING_DIM = 128
TEST_SIZE = 0.2
VALIDATION_SIZE = 0.1
RANDOM_STATE = 42

# Model parameters
TRADITIONAL_MODELS = {
    'naive_bayes': {
        'alpha': 1.0
    },
    'svm_linear': {
        'C': 1.0,
        'kernel': 'linear',
        'max_iter': 1000
    },
    'svm_rbf': {
        'C': 1.0,
        'kernel': 'rbf',
        'max_iter': 1000
    }
}

# Deep learning parameters
DL_PARAMS = {
    'batch_size': 256,
    'epochs': 5,
    'learning_rate': 0.001,
    'dropout_rate': 0.4
}

# Multi-output label classes
OFFENSE_TYPES = [
    'none',
    'aggression',
    'attack',
    'harassment',
    'hate_speech',
    'toxicity',
    'discrimination',
    'other'
]

SEVERITY_LEVELS = ['none', 'low', 'medium', 'high']

# Severity keywords for rule-based labeling
SEVERITY_KEYWORDS = {
    'high': [
        'kill', 'die', 'death', 'threat', 'murder', 'attack', 'destroy',
        'rape', 'stab', 'shoot', 'bomb', 'hang', 'suicide', 'slaughter',
        'execute', 'torture', 'burn', 'assault', 'violence'
    ],
    'medium': [
        'hate', 'stupid', 'idiot', 'ugly', 'loser', 'pathetic', 'disgusting',
        'worthless', 'trash', 'garbage', 'dumb', 'moron', 'freak', 'creep',
        'racist', 'sexist', 'bigot', 'scum', 'filth', 'pig', 'retard'
    ]
    # Everything else that is bullying → 'low'
}
