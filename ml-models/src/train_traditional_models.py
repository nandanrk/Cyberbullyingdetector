"""
Traditional ML models training (Naive Bayes, SVM)
"""

import numpy as np
from sklearn.naive_bayes import MultinomialNB
from sklearn.svm import SVC, LinearSVC
from sklearn.calibration import CalibratedClassifierCV
from sklearn.metrics import classification_report, accuracy_score
import joblib
import os
from config import *


class TraditionalModelTrainer:
    """Trains traditional ML models for cyberbullying detection"""
    
    def __init__(self):
        self.models = {}
        
    def train_naive_bayes(self, X_train, y_train, X_val=None, y_val=None):
        """Train Naive Bayes classifier"""
        print("\n=== Training Naive Bayes Model ===")
        
        # For multi-output, we'll train separate models for each output
        # But for simplicity, let's start with binary classification
        model = MultinomialNB(alpha=TRADITIONAL_MODELS['naive_bayes']['alpha'])
        model.fit(X_train, y_train)
        
        # Evaluate on training data
        train_pred = model.predict(X_train)
        train_acc = accuracy_score(y_train, train_pred)
        print(f"Training Accuracy: {train_acc:.4f}")
        
        # Evaluate on validation data if provided
        if X_val is not None and y_val is not None:
            val_pred = model.predict(X_val)
            val_acc = accuracy_score(y_val, val_pred)
            print(f"Validation Accuracy: {val_acc:.4f}")
            print("\nValidation Classification Report:")
            print(classification_report(y_val, val_pred))
        
        self.models['naive_bayes'] = model
        return model
    
    def train_svm_linear(self, X_train, y_train, X_val=None, y_val=None):
        """Train SVM with linear kernel (LinearSVC — fast on large datasets)"""
        print("\n=== Training SVM (Linear) ===")

        base = LinearSVC(
            C=TRADITIONAL_MODELS['svm_linear']['C'],
            max_iter=TRADITIONAL_MODELS['svm_linear']['max_iter']
        )
        # Wrap with CalibratedClassifierCV to get probability estimates
        model = CalibratedClassifierCV(base, cv=3)
        model.fit(X_train, y_train)

        train_pred = model.predict(X_train)
        train_acc = accuracy_score(y_train, train_pred)
        print(f"Training Accuracy: {train_acc:.4f}")

        if X_val is not None and y_val is not None:
            val_pred = model.predict(X_val)
            val_acc = accuracy_score(y_val, val_pred)
            print(f"Validation Accuracy: {val_acc:.4f}")
            print("\nValidation Classification Report:")
            print(classification_report(y_val, val_pred))

        self.models['svm_linear'] = model
        return model

    def train_svm_rbf(self, X_train, y_train, X_val=None, y_val=None):
        """Train SVM with RBF kernel (sampled subset for speed)"""
        print("\n=== Training SVM (RBF — sampled 50k rows) ===")

        # RBF SVM is O(n^2) — sample to keep it tractable
        import numpy as np
        max_samples = 50000
        if X_train.shape[0] > max_samples:
            idx = np.random.choice(X_train.shape[0], max_samples, replace=False)
            X_sample = X_train[idx]
            y_sample = y_train[idx]
        else:
            X_sample, y_sample = X_train, y_train

        model = SVC(
            C=TRADITIONAL_MODELS['svm_rbf']['C'],
            kernel='rbf',
            max_iter=TRADITIONAL_MODELS['svm_rbf']['max_iter'],
            probability=True
        )
        model.fit(X_sample, y_sample)

        train_pred = model.predict(X_sample)
        train_acc = accuracy_score(y_sample, train_pred)
        print(f"Training Accuracy (sample): {train_acc:.4f}")

        if X_val is not None and y_val is not None:
            val_pred = model.predict(X_val)
            val_acc = accuracy_score(y_val, val_pred)
            print(f"Validation Accuracy: {val_acc:.4f}")
            print("\nValidation Classification Report:")
            print(classification_report(y_val, val_pred))

        self.models['svm_rbf'] = model
        return model
    
    def train_all_models(self, X_train, y_train_dict, X_val=None, y_val_dict=None):
        """Train all traditional models for binary classification"""
        print("\n" + "="*50)
        print("TRAINING TRADITIONAL ML MODELS")
        print("="*50)
        
        # Train for binary classification (is_bullying)
        y_train_binary = y_train_dict['binary']
        y_val_binary = y_val_dict['binary'] if y_val_dict else None
        
        # Train Naive Bayes
        self.train_naive_bayes(X_train, y_train_binary, X_val, y_val_binary)
        
        # Train SVM Linear
        self.train_svm_linear(X_train, y_train_binary, X_val, y_val_binary)
        
        # Train SVM RBF
        self.train_svm_rbf(X_train, y_train_binary, X_val, y_val_binary)
        
        print("\n" + "="*50)
        print("ALL TRADITIONAL MODELS TRAINED")
        print("="*50)
        
        return self.models
    
    def evaluate_on_test(self, X_test, y_test):
        """Evaluate all models on test set"""
        print("\n" + "="*50)
        print("TEST SET EVALUATION")
        print("="*50)
        
        results = {}
        
        for model_name, model in self.models.items():
            print(f"\n{model_name.upper()}:")
            y_pred = model.predict(X_test)
            acc = accuracy_score(y_test, y_pred)
            print(f"Test Accuracy: {acc:.4f}")
            print("\nClassification Report:")
            print(classification_report(y_test, y_pred))
            
            results[model_name] = {
                'accuracy': acc,
                'predictions': y_pred
            }
        
        return results
    
    def save_models(self, models_dir=MODELS_DIR):
        """Save trained models"""
        os.makedirs(models_dir, exist_ok=True)
        
        for model_name, model in self.models.items():
            model_path = os.path.join(models_dir, f'{model_name}.pkl')
            joblib.dump(model, model_path)
            print(f"{model_name} saved to {model_path}")
    
    def load_models(self, models_dir=MODELS_DIR):
        """Load saved models"""
        for model_name in ['naive_bayes', 'svm_linear', 'svm_rbf']:
            model_path = os.path.join(models_dir, f'{model_name}.pkl')
            if os.path.exists(model_path):
                self.models[model_name] = joblib.load(model_path)
                print(f"{model_name} loaded from {model_path}")


if __name__ == "__main__":
    # Test training pipeline
    from data_preprocessing import DataPreprocessor
    from feature_extraction import FeatureExtractor, prepare_labels
    
    # Prepare data
    print("Preparing data...")
    preprocessor = DataPreprocessor()
    df = preprocessor.prepare_dataset()
    train_df, val_df, test_df = preprocessor.split_data()
    
    # Extract features
    print("\nExtracting features...")
    extractor = FeatureExtractor()
    tfidf_features = extractor.extract_tfidf_features(
        train_df['cleaned_text'],
        val_df['cleaned_text'],
        test_df['cleaned_text']
    )
    
    # Prepare labels
    labels, _, _ = prepare_labels(train_df, val_df, test_df)
    
    # Train models
    trainer = TraditionalModelTrainer()
    trainer.train_all_models(
        tfidf_features['train'],
        labels['train'],
        tfidf_features['val'],
        labels['val']
    )
    
    # Evaluate on test set
    test_results = trainer.evaluate_on_test(
        tfidf_features['test'],
        labels['test']['binary']
    )
    
    # Save models
    trainer.save_models()
    extractor.save_vectorizers()
    
    print("\n=== Training Complete ===")
