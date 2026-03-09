"""
Main training script - Orchestrates the entire ML pipeline
"""

import os
import sys
import argparse

# Add src directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from data_preprocessing import DataPreprocessor
from feature_extraction import FeatureExtractor, prepare_labels
from train_traditional_models import TraditionalModelTrainer
from train_deep_models import DeepLearningModelTrainer
from config import *


def main(train_traditional=True, train_deep=True):
    """Main training pipeline"""
    
    print("\n" + "="*70)
    print(" "*15 + "CYBERBULLYING DETECTION SYSTEM")
    print(" "*20 + "ML TRAINING PIPELINE")
    print("="*70)
    
    # Step 1: Data Preprocessing
    print("\n[STEP 1/5] DATA PREPROCESSING")
    print("-" * 70)
    preprocessor = DataPreprocessor()
    
    try:
        df = preprocessor.prepare_dataset()
    except FileNotFoundError:
        print("\n❌ ERROR: Dataset not found!")
        print(f"Please download the dataset and place it in: {DATA_DIR}")
        print("See DATASET_SETUP.md for instructions.")
        return
    
    train_df, val_df, test_df = preprocessor.split_data()
    
    # Step 2: Feature Extraction
    print("\n[STEP 2/5] FEATURE EXTRACTION")
    print("-" * 70)
    extractor = FeatureExtractor()
    
    # Extract TF-IDF features for traditional models
    if train_traditional:
        print("\nExtracting TF-IDF features for traditional ML models...")
        tfidf_features = extractor.extract_tfidf_features(
            train_df['cleaned_text'],
            val_df['cleaned_text'],
            test_df['cleaned_text']
        )
    
    # Extract sequence features for deep learning models
    if train_deep:
        print("\nExtracting sequence features for deep learning models...")
        seq_features = extractor.extract_sequence_features(
            train_df['cleaned_text'],
            val_df['cleaned_text'],
            test_df['cleaned_text']
        )
    
    # Prepare labels
    print("\nPreparing multi-output labels...")
    labels, offense_map, severity_map = prepare_labels(train_df, val_df, test_df)
    
    # Save vectorizers
    extractor.save_vectorizers()
    
    # Step 3: Train Traditional ML Models
    if train_traditional:
        print("\n[STEP 3/5] TRAINING TRADITIONAL ML MODELS")
        print("-" * 70)
        
        traditional_trainer = TraditionalModelTrainer()
        traditional_trainer.train_all_models(
            tfidf_features['train'],
            labels['train'],
            tfidf_features['val'],
            labels['val']
        )
        
        # Evaluate on test set
        print("\nEvaluating traditional models on test set...")
        traditional_results = traditional_trainer.evaluate_on_test(
            tfidf_features['test'],
            labels['test']['binary']
        )
        
        # Save models
        traditional_trainer.save_models()
    
    # Step 4: Train Deep Learning Models
    if train_deep:
        print("\n[STEP 4/5] TRAINING DEEP LEARNING MODELS")
        print("-" * 70)
        
        vocab_size = len(extractor.tokenizer.word_index)
        dl_trainer = DeepLearningModelTrainer(vocab_size)
        
        dl_histories = dl_trainer.train_all_models(
            seq_features['train'],
            labels['train'],
            seq_features['val'],
            labels['val']
        )
        
        # Evaluate on test set
        print("\nEvaluating deep learning models on test set...")
        dl_results = dl_trainer.evaluate_on_test(
            seq_features['test'],
            labels['test']
        )
        
        # Save models
        dl_trainer.save_models()
    
    # Step 5: Summary
    print("\n[STEP 5/5] TRAINING SUMMARY")
    print("-" * 70)
    print("\n✓ All models trained successfully!")
    print(f"✓ Models saved to: {MODELS_DIR}")
    print(f"✓ Vectorizers saved to: {MODELS_DIR}")
    
    if train_traditional:
        print("\nTraditional Models:")
        for model_name in traditional_trainer.models.keys():
            print(f"  ✓ {model_name}")
    
    if train_deep:
        print("\nDeep Learning Models:")
        for model_name in dl_trainer.models.keys():
            print(f"  ✓ {model_name}")
    
    print("\n" + "="*70)
    print("TRAINING COMPLETE!")
    print("="*70)
    print("\nNext steps:")
    print("1. Start the ML API server: python src/model_api.py")
    print("2. Set up the backend API (Node.js)")
    print("3. Set up the frontend (React)")
    print("="*70 + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='Train cyberbullying detection models')
    parser.add_argument('--traditional-only', action='store_true', 
                        help='Train only traditional ML models')
    parser.add_argument('--deep-only', action='store_true',
                        help='Train only deep learning models')
    
    args = parser.parse_args()
    
    train_traditional = not args.deep_only
    train_deep = not args.traditional_only
    
    main(train_traditional=train_traditional, train_deep=train_deep)
