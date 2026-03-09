# Dataset Setup Instructions

## Step 1: Download Dataset from Kaggle

### Option 1: Manual Download (Recommended for first time)
1. Go to: https://www.kaggle.com/datasets/andrewmvd/cyberbullying-classification
2. Click "Download" button (you may need to sign in to Kaggle)
3. Extract the downloaded ZIP file
4. Copy the CSV file to `ml-models/data/` directory

### Option 2: Using Kaggle API (Automated)
```bash
# Install Kaggle CLI
pip install kaggle

# Set up Kaggle credentials (get from https://www.kaggle.com/settings)
# Place kaggle.json in: C:\Users\<YourUsername>\.kaggle\

# Download dataset
kaggle datasets download -d andrewmvd/cyberbullying-classification -p ml-models/data/

# Extract
cd ml-models/data
tar -xf cyberbullying-classification.zip
```

## Step 2: Verify Dataset
After downloading, you should have a CSV file in `ml-models/data/` directory.

Run this to verify:
```bash
cd ml-models
python -c "import pandas as pd; df = pd.read_csv('data/cyberbullying_tweets.csv'); print(f'Dataset loaded: {df.shape[0]} rows, {df.shape[1]} columns')"
```

## Expected Dataset Structure
- **Rows**: ~47,000 tweets
- **Columns**: 
  - `tweet_text` or similar (text content)
  - `cyberbullying_type` or `label` (classification label)
