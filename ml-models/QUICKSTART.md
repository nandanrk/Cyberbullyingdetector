# ML Models - Quick Start Guide

## Setup

### 1. Activate Virtual Environment
```bash
cd ml-models
.\venv\Scripts\activate  # Windows
```

### 2. Download Dataset
Follow instructions in `DATASET_SETUP.md` to download the Kaggle cyberbullying dataset.

Place the CSV file in `ml-models/data/` directory.

### 3. Verify Setup
```bash
python -c "import pandas as pd; print('✓ Setup OK')"
```

## Training Models

### Train All Models (Recommended)
```bash
python src/train_all.py
```

This will:
- Preprocess the dataset
- Create multi-output labels
- Train all 5 models (NB, 2×SVM, CNN, DNN)
- Evaluate on test set
- Save models to `models/` directory

### Train Only Traditional Models
```bash
python src/train_all.py --traditional-only
```

### Train Only Deep Learning Models
```bash
python src/train_all.py --deep-only
```

## Running the ML API Server

After training, start the Flask API server:

```bash
python src/model_api.py
```

The API will be available at `http://localhost:5000`

### API Endpoints

**Health Check:**
```bash
curl http://localhost:5000/health
```

**Predict:**
```bash
curl -X POST http://localhost:5000/predict \
  -H "Content-Type: application/json" \
  -d "{\"text\": \"Your text here\"}"
```

**List Models:**
```bash
curl http://localhost:5000/models
```

## Testing Individual Modules

### Test Data Preprocessing
```bash
python src/data_preprocessing.py
```

### Test Feature Extraction
```bash
python src/feature_extraction.py
```

### Test Traditional Models
```bash
python src/train_traditional_models.py
```

### Test Deep Learning Models
```bash
python src/train_deep_models.py
```

## Expected Output

After successful training, you should have:

```
ml-models/
├── models/
│   ├── naive_bayes.pkl
│   ├── svm_linear.pkl
│   ├── svm_rbf.pkl
│   ├── cnn_final.keras
│   ├── cnn_best.keras
│   ├── dnn_final.keras
│   ├── dnn_best.keras
│   ├── tfidf_vectorizer.pkl
│   └── tokenizer.pkl
```

## Troubleshooting

### Dataset Not Found
- Ensure CSV file is in `ml-models/data/` directory
- Check the filename matches in `config.py`

### Memory Issues
- Reduce `MAX_FEATURES_TFIDF` in `config.py`
- Reduce `batch_size` in `config.py`
- Train models separately using `--traditional-only` or `--deep-only`

### Import Errors
- Ensure virtual environment is activated
- Run `pip install -r requirements.txt` again

## Next Steps

Once models are trained and API is running:
1. Set up the backend (Node.js + Express)
2. Set up the frontend (React)
3. Connect all components together
