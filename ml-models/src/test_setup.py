"""
Test script to verify the ML pipeline setup
"""

import os
import sys

# Add src directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_imports():
    """Test if all required packages are installed"""
    print("\n=== Testing Package Imports ===")
    
    packages = [
        ('numpy', 'NumPy'),
        ('pandas', 'Pandas'),
        ('sklearn', 'scikit-learn'),
        ('tensorflow', 'TensorFlow'),
        ('nltk', 'NLTK'),
        ('spacy', 'spaCy'),
        ('joblib', 'Joblib'),
        ('flask', 'Flask'),
        ('flask_cors', 'Flask-CORS'),
        ('matplotlib', 'Matplotlib'),
        ('seaborn', 'Seaborn'),
        ('imblearn', 'imbalanced-learn'),
        ('wordcloud', 'WordCloud')
    ]
    
    failed = []
    
    for package, name in packages:
        try:
            __import__(package)
            print(f"✓ {name}")
        except ImportError as e:
            print(f"✗ {name} - {str(e)}")
            failed.append(name)
    
    if failed:
        print(f"\n❌ Failed to import: {', '.join(failed)}")
        print("Run: pip install -r requirements.txt")
        return False
    else:
        print("\n✅ All packages imported successfully!")
        return True


def test_nltk_data():
    """Test if NLTK data is downloaded"""
    print("\n=== Testing NLTK Data ===")
    
    import nltk
    
    try:
        nltk.data.find('tokenizers/punkt')
        print("✓ NLTK punkt tokenizer")
    except LookupError:
        print("✗ NLTK punkt tokenizer - downloading...")
        nltk.download('punkt')
    
    try:
        nltk.data.find('corpora/stopwords')
        print("✓ NLTK stopwords")
    except LookupError:
        print("✗ NLTK stopwords - downloading...")
        nltk.download('stopwords')
    
    print("✅ NLTK data ready!")
    return True


def test_modules():
    """Test if custom modules can be imported"""
    print("\n=== Testing Custom Modules ===")
    
    modules = [
        'config',
        'data_preprocessing',
        'feature_extraction',
        'train_traditional_models',
        'train_deep_models',
        'model_api'
    ]
    
    failed = []
    
    for module in modules:
        try:
            __import__(module)
            print(f"✓ {module}.py")
        except Exception as e:
            print(f"✗ {module}.py - {str(e)}")
            failed.append(module)
    
    if failed:
        print(f"\n❌ Failed to import: {', '.join(failed)}")
        return False
    else:
        print("\n✅ All custom modules imported successfully!")
        return True


def test_dataset():
    """Test if dataset exists"""
    print("\n=== Testing Dataset ===")
    
    from config import DATASET_PATH, DATA_DIR
    
    if os.path.exists(DATASET_PATH):
        print(f"✓ Dataset found: {DATASET_PATH}")
        
        # Try to load it
        try:
            import pandas as pd
            df = pd.read_csv(DATASET_PATH)
            print(f"✓ Dataset loaded: {df.shape[0]} rows, {df.shape[1]} columns")
            print(f"✓ Columns: {list(df.columns)}")
            print("\n✅ Dataset is ready for training!")
            return True
        except Exception as e:
            print(f"✗ Error loading dataset: {str(e)}")
            return False
    else:
        print(f"✗ Dataset not found: {DATASET_PATH}")
        print(f"\n📥 Please download the dataset:")
        print(f"   1. Go to: https://www.kaggle.com/datasets/andrewmvd/cyberbullying-classification")
        print(f"   2. Download and extract the CSV file")
        print(f"   3. Place it in: {DATA_DIR}")
        print(f"\nSee DATASET_SETUP.md for detailed instructions.")
        return False


def test_directories():
    """Test if required directories exist"""
    print("\n=== Testing Directory Structure ===")
    
    from config import DATA_DIR, MODELS_DIR
    
    directories = [
        DATA_DIR,
        MODELS_DIR,
        os.path.join(os.path.dirname(__file__), '..', 'notebooks'),
        os.path.join(os.path.dirname(__file__), '..', 'tests')
    ]
    
    for directory in directories:
        if os.path.exists(directory):
            print(f"✓ {directory}")
        else:
            print(f"✗ {directory} - creating...")
            os.makedirs(directory, exist_ok=True)
            print(f"  ✓ Created")
    
    print("\n✅ Directory structure is ready!")
    return True


def main():
    """Run all tests"""
    print("\n" + "="*70)
    print(" "*20 + "ML PIPELINE SETUP TEST")
    print("="*70)
    
    results = []
    
    # Test imports
    results.append(("Package Imports", test_imports()))
    
    # Test NLTK data
    results.append(("NLTK Data", test_nltk_data()))
    
    # Test directories
    results.append(("Directory Structure", test_directories()))
    
    # Test custom modules
    results.append(("Custom Modules", test_modules()))
    
    # Test dataset
    results.append(("Dataset", test_dataset()))
    
    # Summary
    print("\n" + "="*70)
    print(" "*25 + "TEST SUMMARY")
    print("="*70)
    
    all_passed = True
    for test_name, passed in results:
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"{test_name:.<50} {status}")
        if not passed:
            all_passed = False
    
    print("="*70)
    
    if all_passed:
        print("\n🎉 All tests passed! You're ready to train models!")
        print("\nNext step: python src/train_all.py")
    else:
        print("\n⚠️  Some tests failed. Please fix the issues above.")
        print("\nCommon fixes:")
        print("  - Install packages: pip install -r requirements.txt")
        print("  - Download dataset: See DATASET_SETUP.md")
    
    print("\n" + "="*70 + "\n")


if __name__ == "__main__":
    main()
