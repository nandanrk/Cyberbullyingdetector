"""
Deep Learning models training (CNN, DNN)
"""

import numpy as np
import tensorflow as tf
from tensorflow import keras
from tensorflow.keras import layers, models
from tensorflow.keras.callbacks import EarlyStopping, ModelCheckpoint
from sklearn.metrics import classification_report, accuracy_score
import os
from config import *


class DeepLearningModelTrainer:
    """Trains deep learning models for cyberbullying detection"""
    
    def __init__(self, vocab_size, max_length=MAX_LEN_SEQUENCES):
        self.vocab_size = vocab_size
        self.max_length = max_length
        self.models = {}
        
    def build_cnn_model(self, num_classes_offense=7, num_classes_severity=4):
        """Build CNN model for text classification with multi-output"""
        print("\n=== Building CNN Model ===")
        
        # Input layer
        input_layer = layers.Input(shape=(self.max_length,))
        
        # Embedding layer
        embedding = layers.Embedding(
            input_dim=self.vocab_size + 1,
            output_dim=EMBEDDING_DIM,
            input_length=self.max_length
        )(input_layer)
        
        # Convolutional layers with different filter sizes
        conv1 = layers.Conv1D(128, 3, activation='relu', padding='same')(embedding)
        pool1 = layers.MaxPooling1D(2)(conv1)
        
        conv2 = layers.Conv1D(64, 3, activation='relu', padding='same')(pool1)
        pool2 = layers.MaxPooling1D(2)(conv2)
        
        conv3 = layers.Conv1D(32, 3, activation='relu', padding='same')(pool2)
        pool3 = layers.GlobalMaxPooling1D()(conv3)
        
        # Dense layers
        dense1 = layers.Dense(128, activation='relu')(pool3)
        dropout1 = layers.Dropout(DL_PARAMS['dropout_rate'])(dense1)
        
        dense2 = layers.Dense(64, activation='relu')(dropout1)
        dropout2 = layers.Dropout(DL_PARAMS['dropout_rate'])(dense2)
        
        # Multi-output layers
        output_binary = layers.Dense(1, activation='sigmoid', name='binary_output')(dropout2)
        output_offense = layers.Dense(num_classes_offense, activation='softmax', name='offense_output')(dropout2)
        output_severity = layers.Dense(num_classes_severity, activation='softmax', name='severity_output')(dropout2)
        
        # Create model
        model = models.Model(
            inputs=input_layer,
            outputs=[output_binary, output_offense, output_severity]
        )
        
        # Compile model
        model.compile(
            optimizer=keras.optimizers.Adam(learning_rate=DL_PARAMS['learning_rate']),
            loss={
                'binary_output': 'binary_crossentropy',
                'offense_output': 'sparse_categorical_crossentropy',
                'severity_output': 'sparse_categorical_crossentropy'
            },
            loss_weights={
                'binary_output': 1.0,
                'offense_output': 0.5,
                'severity_output': 0.5
            },
            metrics={
                'binary_output': 'accuracy',
                'offense_output': 'accuracy',
                'severity_output': 'accuracy'
            }
        )
        
        print(model.summary())
        self.models['cnn'] = model
        return model
    
    def build_dnn_model(self, num_classes_offense=7, num_classes_severity=4):
        """Build DNN model for text classification with multi-output"""
        print("\n=== Building DNN Model ===")
        
        # Input layer
        input_layer = layers.Input(shape=(self.max_length,))
        
        # Embedding layer
        embedding = layers.Embedding(
            input_dim=self.vocab_size + 1,
            output_dim=EMBEDDING_DIM,
            input_length=self.max_length
        )(input_layer)
        
        # Flatten
        flatten = layers.Flatten()(embedding)
        
        # Dense layers
        dense1 = layers.Dense(256, activation='relu')(flatten)
        dropout1 = layers.Dropout(DL_PARAMS['dropout_rate'])(dense1)
        
        dense2 = layers.Dense(128, activation='relu')(dropout1)
        dropout2 = layers.Dropout(DL_PARAMS['dropout_rate'])(dense2)
        
        dense3 = layers.Dense(64, activation='relu')(dropout2)
        dropout3 = layers.Dropout(DL_PARAMS['dropout_rate'])(dense3)
        
        # Multi-output layers
        output_binary = layers.Dense(1, activation='sigmoid', name='binary_output')(dropout3)
        output_offense = layers.Dense(num_classes_offense, activation='softmax', name='offense_output')(dropout3)
        output_severity = layers.Dense(num_classes_severity, activation='softmax', name='severity_output')(dropout3)
        
        # Create model
        model = models.Model(
            inputs=input_layer,
            outputs=[output_binary, output_offense, output_severity]
        )
        
        # Compile model
        model.compile(
            optimizer=keras.optimizers.Adam(learning_rate=DL_PARAMS['learning_rate']),
            loss={
                'binary_output': 'binary_crossentropy',
                'offense_output': 'sparse_categorical_crossentropy',
                'severity_output': 'sparse_categorical_crossentropy'
            },
            loss_weights={
                'binary_output': 1.0,
                'offense_output': 0.5,
                'severity_output': 0.5
            },
            metrics={
                'binary_output': 'accuracy',
                'offense_output': 'accuracy',
                'severity_output': 'accuracy'
            }
        )
        
        print(model.summary())
        self.models['dnn'] = model
        return model
    
    def train_model(self, model_name, model, X_train, y_train_dict, X_val=None, y_val_dict=None):
        """Train a deep learning model"""
        print(f"\n=== Training {model_name.upper()} Model ===")
        
        # Prepare training labels
        y_train = {
            'binary_output': y_train_dict['binary'],
            'offense_output': y_train_dict['offense'],
            'severity_output': y_train_dict['severity']
        }
        
        # Prepare validation labels if provided
        validation_data = None
        if X_val is not None and y_val_dict is not None:
            y_val = {
                'binary_output': y_val_dict['binary'],
                'offense_output': y_val_dict['offense'],
                'severity_output': y_val_dict['severity']
            }
            validation_data = (X_val, y_val)
        
        # Deep learning parameters — use larger batch for speed
        callbacks = [
            EarlyStopping(
                monitor='val_loss' if validation_data else 'loss',
                patience=2,
                restore_best_weights=True
            ),
            ModelCheckpoint(
                os.path.join(MODELS_DIR, f'{model_name}_best.keras'),
                monitor='val_loss' if validation_data else 'loss',
                save_best_only=True
            )
        ]
        
        # Train model
        history = model.fit(
            X_train,
            y_train,
            batch_size=DL_PARAMS['batch_size'],
            epochs=DL_PARAMS['epochs'],
            validation_data=validation_data,
            callbacks=callbacks,
            verbose=1
        )
        
        return history
    
    def train_all_models(self, X_train, y_train_dict, X_val=None, y_val_dict=None,
                         max_samples=30000):
        """Train all deep learning models on a sampled subset (CPU-friendly)."""
        print("\n" + "="*50)
        print("TRAINING DEEP LEARNING MODELS")
        print("="*50)

        # Sample for CPU training — full 447k is impractical without a GPU
        n = X_train.shape[0]
        if n > max_samples:
            print(f"\nSampling {max_samples:,} rows from {n:,} for CPU training...")
            idx = np.random.choice(n, max_samples, replace=False)
            X_sample = X_train[idx]
            y_sample = {k: v[idx] for k, v in y_train_dict.items()}
        else:
            X_sample, y_sample = X_train, y_train_dict

        # Build and train CNN
        cnn_model = self.build_cnn_model()
        cnn_history = self.train_model('cnn', cnn_model, X_sample, y_sample, X_val, y_val_dict)

        # Build and train DNN
        dnn_model = self.build_dnn_model()
        dnn_history = self.train_model('dnn', dnn_model, X_sample, y_sample, X_val, y_val_dict)

        print("\n" + "="*50)
        print("ALL DEEP LEARNING MODELS TRAINED")
        print("="*50)

        return {'cnn': cnn_history, 'dnn': dnn_history}
    
    def evaluate_on_test(self, X_test, y_test_dict):
        """Evaluate all models on test set"""
        print("\n" + "="*50)
        print("DEEP LEARNING TEST SET EVALUATION")
        print("="*50)
        
        y_test = {
            'binary_output': y_test_dict['binary'],
            'offense_output': y_test_dict['offense'],
            'severity_output': y_test_dict['severity']
        }
        
        results = {}
        
        for model_name, model in self.models.items():
            print(f"\n{model_name.upper()}:")
            test_results = model.evaluate(X_test, y_test, verbose=0)
            
            # Get predictions
            predictions = model.predict(X_test, verbose=0)
            
            # Binary predictions
            binary_pred = (predictions[0] > 0.5).astype(int).flatten()
            binary_acc = accuracy_score(y_test_dict['binary'], binary_pred)
            
            # Offense predictions
            offense_pred = np.argmax(predictions[1], axis=1)
            offense_acc = accuracy_score(y_test_dict['offense'], offense_pred)
            
            # Severity predictions
            severity_pred = np.argmax(predictions[2], axis=1)
            severity_acc = accuracy_score(y_test_dict['severity'], severity_pred)
            
            print(f"Binary Classification Accuracy: {binary_acc:.4f}")
            print(f"Offense Type Accuracy: {offense_acc:.4f}")
            print(f"Severity Level Accuracy: {severity_acc:.4f}")
            
            print("\nBinary Classification Report:")
            print(classification_report(y_test_dict['binary'], binary_pred))
            
            results[model_name] = {
                'binary_accuracy': binary_acc,
                'offense_accuracy': offense_acc,
                'severity_accuracy': severity_acc,
                'predictions': predictions
            }
        
        return results
    
    def save_models(self, models_dir=MODELS_DIR):
        """Save trained models"""
        os.makedirs(models_dir, exist_ok=True)
        
        for model_name, model in self.models.items():
            model_path = os.path.join(models_dir, f'{model_name}_final.keras')
            model.save(model_path)
            print(f"{model_name} saved to {model_path}")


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
    seq_features = extractor.extract_sequence_features(
        train_df['cleaned_text'],
        val_df['cleaned_text'],
        test_df['cleaned_text']
    )
    
    # Prepare labels
    labels, _, _ = prepare_labels(train_df, val_df, test_df)
    
    # Get vocabulary size
    vocab_size = len(extractor.tokenizer.word_index)
    
    # Train models
    trainer = DeepLearningModelTrainer(vocab_size)
    histories = trainer.train_all_models(
        seq_features['train'],
        labels['train'],
        seq_features['val'],
        labels['val']
    )
    
    # Evaluate on test set
    test_results = trainer.evaluate_on_test(
        seq_features['test'],
        labels['test']
    )
    
    # Save models
    trainer.save_models()
    extractor.save_vectorizers()
    
    print("\n=== Deep Learning Training Complete ===")
