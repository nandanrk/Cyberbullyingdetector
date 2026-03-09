"""
Feature extraction module for traditional ML and deep learning models
"""

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from tensorflow.keras.preprocessing.text import Tokenizer
from tensorflow.keras.preprocessing.sequence import pad_sequences
import joblib
import os
from config import *


class FeatureExtractor:
    """Handles feature extraction for ML models"""
    
    def __init__(self):
        self.tfidf_vectorizer = None
        self.tokenizer = None
        
    def extract_tfidf_features(self, train_texts, val_texts=None, test_texts=None):
        """Extract TF-IDF features for traditional ML models"""
        print("\n=== Extracting TF-IDF Features ===")
        
        # Initialize and fit vectorizer on training data
        self.tfidf_vectorizer = TfidfVectorizer(
            max_features=MAX_FEATURES_TFIDF,
            ngram_range=(1, 2),  # Unigrams and bigrams
            min_df=2,
            max_df=0.95
        )
        
        X_train = self.tfidf_vectorizer.fit_transform(train_texts)
        print(f"TF-IDF feature shape: {X_train.shape}")
        
        results = {'train': X_train}
        
        if val_texts is not None:
            X_val = self.tfidf_vectorizer.transform(val_texts)
            results['val'] = X_val
            print(f"Validation features: {X_val.shape}")
        
        if test_texts is not None:
            X_test = self.tfidf_vectorizer.transform(test_texts)
            results['test'] = X_test
            print(f"Test features: {X_test.shape}")
        
        return results
    
    def extract_sequence_features(self, train_texts, val_texts=None, test_texts=None):
        """Extract sequence features for deep learning models"""
        print("\n=== Extracting Sequence Features ===")
        
        # Initialize tokenizer
        self.tokenizer = Tokenizer(num_words=MAX_FEATURES_TFIDF, oov_token='<OOV>')
        self.tokenizer.fit_on_texts(train_texts)
        
        # Convert texts to sequences
        X_train_seq = self.tokenizer.texts_to_sequences(train_texts)
        X_train = pad_sequences(X_train_seq, maxlen=MAX_LEN_SEQUENCES, padding='post', truncating='post')
        
        print(f"Sequence feature shape: {X_train.shape}")
        print(f"Vocabulary size: {len(self.tokenizer.word_index)}")
        
        results = {'train': X_train}
        
        if val_texts is not None:
            X_val_seq = self.tokenizer.texts_to_sequences(val_texts)
            X_val = pad_sequences(X_val_seq, maxlen=MAX_LEN_SEQUENCES, padding='post', truncating='post')
            results['val'] = X_val
            print(f"Validation sequences: {X_val.shape}")
        
        if test_texts is not None:
            X_test_seq = self.tokenizer.texts_to_sequences(test_texts)
            X_test = pad_sequences(X_test_seq, maxlen=MAX_LEN_SEQUENCES, padding='post', truncating='post')
            results['test'] = X_test
            print(f"Test sequences: {X_test.shape}")
        
        return results
    
    def save_vectorizers(self, models_dir=MODELS_DIR):
        """Save fitted vectorizers for later use"""
        os.makedirs(models_dir, exist_ok=True)
        
        if self.tfidf_vectorizer is not None:
            tfidf_path = os.path.join(models_dir, 'tfidf_vectorizer.pkl')
            joblib.dump(self.tfidf_vectorizer, tfidf_path)
            print(f"TF-IDF vectorizer saved to {tfidf_path}")
        
        if self.tokenizer is not None:
            tokenizer_path = os.path.join(models_dir, 'tokenizer.pkl')
            joblib.dump(self.tokenizer, tokenizer_path)
            print(f"Tokenizer saved to {tokenizer_path}")
    
    def load_vectorizers(self, models_dir=MODELS_DIR):
        """Load saved vectorizers"""
        tfidf_path = os.path.join(models_dir, 'tfidf_vectorizer.pkl')
        tokenizer_path = os.path.join(models_dir, 'tokenizer.pkl')
        
        if os.path.exists(tfidf_path):
            self.tfidf_vectorizer = joblib.load(tfidf_path)
            print(f"TF-IDF vectorizer loaded from {tfidf_path}")
        
        if os.path.exists(tokenizer_path):
            self.tokenizer = joblib.load(tokenizer_path)
            print(f"Tokenizer loaded from {tokenizer_path}")


def prepare_labels(train_df, val_df, test_df):
    """Prepare labels for multi-output classification"""
    print("\n=== Preparing Labels ===")
    
    # Binary labels
    y_train_binary = train_df['is_bullying'].values
    y_val_binary = val_df['is_bullying'].values
    y_test_binary = test_df['is_bullying'].values
    
    # Offense type labels (encode as integers) — must match OFFENSE_TYPES in config.py
    offense_mapping = {
        'none': 0, 'aggression': 1, 'attack': 2,
        'harassment': 3, 'hate_speech': 4, 'toxicity': 5, 'discrimination': 6
    }

    y_train_offense = train_df['offense_type'].map(offense_mapping).fillna(0).astype(int).values
    y_val_offense = val_df['offense_type'].map(offense_mapping).fillna(0).astype(int).values
    y_test_offense = test_df['offense_type'].map(offense_mapping).fillna(0).astype(int).values

    # Severity labels (encode as integers) — 'none' for non-bullying rows
    severity_mapping = {'none': 0, 'low': 1, 'medium': 2, 'high': 3}

    y_train_severity = train_df['severity'].map(severity_mapping).fillna(0).astype(int).values
    y_val_severity = val_df['severity'].map(severity_mapping).fillna(0).astype(int).values
    y_test_severity = test_df['severity'].map(severity_mapping).fillna(0).astype(int).values
    
    labels = {
        'train': {
            'binary': y_train_binary,
            'offense': y_train_offense,
            'severity': y_train_severity
        },
        'val': {
            'binary': y_val_binary,
            'offense': y_val_offense,
            'severity': y_val_severity
        },
        'test': {
            'binary': y_test_binary,
            'offense': y_test_offense,
            'severity': y_test_severity
        }
    }
    
    print(f"Label shapes:")
    print(f"  Binary: {y_train_binary.shape}")
    print(f"  Offense: {y_train_offense.shape}")
    print(f"  Severity: {y_train_severity.shape}")
    
    return labels, offense_mapping, severity_mapping


if __name__ == "__main__":
    # Test feature extraction
    from data_preprocessing import DataPreprocessor
    
    preprocessor = DataPreprocessor()
    df = preprocessor.prepare_dataset()
    train_df, val_df, test_df = preprocessor.split_data()
    
    # Extract features
    extractor = FeatureExtractor()
    
    # TF-IDF features
    tfidf_features = extractor.extract_tfidf_features(
        train_df['cleaned_text'],
        val_df['cleaned_text'],
        test_df['cleaned_text']
    )
    
    # Sequence features
    seq_features = extractor.extract_sequence_features(
        train_df['cleaned_text'],
        val_df['cleaned_text'],
        test_df['cleaned_text']
    )
    
    # Prepare labels
    labels, offense_map, severity_map = prepare_labels(train_df, val_df, test_df)
    
    # Save vectorizers
    extractor.save_vectorizers()
    
    print("\n=== Feature Extraction Complete ===")
