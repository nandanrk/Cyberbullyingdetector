"""
Data preprocessing module.
Loads the pre-labeled combined dataset produced by prepare_dataset.py.
"""

import pandas as pd
import numpy as np
import re
import nltk
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize
from sklearn.model_selection import train_test_split
from config import *

# Contraction expansion map — prevents "I'll" → "ill" (a stopword) after punctuation strip
CONTRACTIONS = {
    "i'll": "i will", "you'll": "you will", "he'll": "he will",
    "she'll": "she will", "we'll": "we will", "they'll": "they will",
    "i'm": "i am", "you're": "you are", "he's": "he is",
    "she's": "she is", "it's": "it is", "we're": "we are",
    "they're": "they are", "i've": "i have", "you've": "you have",
    "we've": "we have", "they've": "they have", "i'd": "i would",
    "you'd": "you would", "he'd": "he would", "she'd": "she would",
    "we'd": "we would", "they'd": "they would", "won't": "will not",
    "can't": "cannot", "couldn't": "could not", "wouldn't": "would not",
    "shouldn't": "should not", "isn't": "is not", "aren't": "are not",
    "wasn't": "was not", "weren't": "were not", "don't": "do not",
    "doesn't": "does not", "didn't": "did not", "hadn't": "had not",
    "hasn't": "has not", "haven't": "have not", "that's": "that is",
    "what's": "what is", "let's": "let us", "gonna": "going to",
    "wanna": "want to", "gotta": "got to",
}

_CONTRACTION_RE = re.compile(
    r'\b(' + '|'.join(re.escape(k) for k in CONTRACTIONS) + r')\b'
)

# Download required NLTK data
for resource, path in [('punkt', 'tokenizers/punkt'), ('stopwords', 'corpora/stopwords'),
                       ('punkt_tab', 'tokenizers/punkt_tab')]:
    try:
        nltk.data.find(path)
    except LookupError:
        nltk.download(resource)


class DataPreprocessor:
    """Handles data loading, cleaning, and preprocessing.
    Expects the combined CSV produced by prepare_dataset.py.
    """

    def __init__(self, dataset_path=DATASET_PATH):
        self.dataset_path = dataset_path
        self.stop_words = set(stopwords.words('english'))
        self.df = None

    def load_data(self):
        """Load the pre-labeled combined dataset."""
        print(f"Loading dataset from {self.dataset_path}...")
        self.df = pd.read_csv(self.dataset_path)
        print(f"Loaded: {self.df.shape[0]:,} rows, {self.df.shape[1]} columns")
        print(f"Columns: {list(self.df.columns)}")
        return self.df

    def clean_text(self, text):
        """Clean and normalise text."""
        if pd.isna(text):
            return ""
        text = str(text).lower()
        # Expand contractions BEFORE stripping punctuation so "i'll" → "i will"
        # not "ill" (which is an NLTK stopword and would be silently removed)
        text = _CONTRACTION_RE.sub(lambda m: CONTRACTIONS[m.group(0)], text)
        text = re.sub(r'http\S+|www\S+|https\S+', '', text, flags=re.MULTILINE)
        text = re.sub(r'@\w+|#\w+', '', text)
        text = re.sub(r'[^a-zA-Z\s]', '', text)
        text = re.sub(r'\s+', ' ', text).strip()
        return text

    def tokenize_and_remove_stopwords(self, text):
        """Tokenise and remove stopwords."""
        tokens = word_tokenize(text)
        filtered = [w for w in tokens if w not in self.stop_words and len(w) > 2]
        return ' '.join(filtered)

    def preprocess_text(self, text):
        """Full text preprocessing pipeline."""
        return self.tokenize_and_remove_stopwords(self.clean_text(text))

    def prepare_dataset(self):
        """Load and preprocess the combined dataset."""
        print("\n=== Dataset Preparation ===")

        self.load_data()

        # Verify required columns exist
        required = [TEXT_COLUMN, LABEL_COLUMN, OFFENSE_COLUMN, SEVERITY_COLUMN]
        missing = [c for c in required if c not in self.df.columns]
        if missing:
            raise ValueError(
                f"Missing columns: {missing}. "
                "Run 'python src/prepare_dataset.py' first."
            )

        # Clean text
        print("Preprocessing text (this may take a few minutes)...")
        self.df['cleaned_text'] = self.df[TEXT_COLUMN].apply(self.preprocess_text)

        # Drop empty rows
        self.df = self.df[self.df['cleaned_text'].str.len() > 0].reset_index(drop=True)

        print(f"\nFinal dataset size: {len(self.df):,} rows")

        print("\nis_bullying distribution:")
        print(self.df[LABEL_COLUMN].value_counts())

        print("\noffense_type distribution:")
        print(self.df[OFFENSE_COLUMN].value_counts())

        print("\nseverity distribution:")
        print(self.df[SEVERITY_COLUMN].value_counts())

        return self.df
    
    def split_data(self, test_size=TEST_SIZE, val_size=VALIDATION_SIZE, random_state=RANDOM_STATE):
        """Split data into train, validation, and test sets."""
        print("\n=== Splitting Data ===")

        train_val_df, test_df = train_test_split(
            self.df,
            test_size=test_size,
            random_state=random_state,
            stratify=self.df[LABEL_COLUMN]
        )

        val_size_adjusted = val_size / (1 - test_size)
        train_df, val_df = train_test_split(
            train_val_df,
            test_size=val_size_adjusted,
            random_state=random_state,
            stratify=train_val_df[LABEL_COLUMN]
        )

        print(f"Train set:      {len(train_df):,} samples")
        print(f"Validation set: {len(val_df):,} samples")
        print(f"Test set:       {len(test_df):,} samples")

        return train_df, val_df, test_df


if __name__ == "__main__":
    preprocessor = DataPreprocessor()
    df = preprocessor.prepare_dataset()
    train_df, val_df, test_df = preprocessor.split_data()
    print("\n=== Preprocessing Complete ===")
    print("Dataset ready for model training!")
