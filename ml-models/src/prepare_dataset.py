"""
Dataset merger script - combines all 8 cyberbullying datasets into one
and applies multi-output labeling strategy.

Run this ONCE to prepare the combined dataset:
    python src/prepare_dataset.py
"""

import pandas as pd
import numpy as np
import os
import sys

sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from config import DATA_DIR, SEVERITY_KEYWORDS

# ─── Dataset source paths ────────────────────────────────────────────────────
DATASET_SOURCE_DIR = r'D:\wallpapers\data set  for cyberbullying system'

# Each dataset mapped to its offense_type label
DATASET_FILES = {
    'aggression_parsed_dataset.csv':      'aggression',
    'attack_parsed_dataset.csv':          'attack',
    'kaggle_parsed_dataset.csv':          'hate_speech',
    'toxicity_parsed_dataset.csv':        'toxicity',
    'twitter_parsed_dataset.csv':         'harassment',
    'twitter_racism_parsed_dataset.csv':  'discrimination',
    'twitter_sexism_parsed_dataset.csv':  'discrimination',
    'youtube_parsed_dataset.csv':         'harassment',
}

OUTPUT_PATH = os.path.join(DATA_DIR, 'cyberbullying_combined.csv')


def determine_severity(text, is_bullying):
    """Keyword-based severity scoring. Non-bullying rows get 'none'."""
    if not is_bullying:
        return 'none'

    text_lower = str(text).lower()

    if any(kw in text_lower for kw in SEVERITY_KEYWORDS['high']):
        return 'high'
    elif any(kw in text_lower for kw in SEVERITY_KEYWORDS['medium']):
        return 'medium'
    else:
        return 'low'


def load_and_tag(filepath, offense_type):
    """Load a single CSV and extract Text + oh_label columns."""
    df = pd.read_csv(filepath)

    # Normalise column names (some files use different casing)
    df.columns = [c.strip() for c in df.columns]

    # Find the text column
    text_col = None
    for candidate in ['Text', 'text', 'tweet_text', 'comment_text']:
        if candidate in df.columns:
            text_col = candidate
            break
    if text_col is None:
        raise ValueError(f"No text column found in {filepath}. Columns: {df.columns.tolist()}")

    # Find the label column
    label_col = 'oh_label' if 'oh_label' in df.columns else None
    if label_col is None:
        raise ValueError(f"No oh_label column found in {filepath}")

    result = pd.DataFrame()
    result['text'] = df[text_col].astype(str)
    result['is_bullying'] = df[label_col].apply(lambda x: 1 if float(x) >= 1 else 0)
    result['offense_type'] = result['is_bullying'].apply(
        lambda b: offense_type if b == 1 else 'none'
    )
    result['source'] = os.path.basename(filepath)

    return result


def merge_datasets():
    print("\n" + "=" * 60)
    print("  DATASET MERGER & LABELING")
    print("=" * 60)

    frames = []
    total_rows = 0

    for filename, offense_type in DATASET_FILES.items():
        filepath = os.path.join(DATASET_SOURCE_DIR, filename)
        if not os.path.exists(filepath):
            print(f"  ⚠  Skipping (not found): {filename}")
            continue

        print(f"\n  Loading: {filename}")
        df = load_and_tag(filepath, offense_type)
        print(f"    Rows: {len(df):,}  |  Bullying: {df['is_bullying'].sum():,}  |  Safe: {(df['is_bullying']==0).sum():,}")
        frames.append(df)
        total_rows += len(df)

    print(f"\n  Merging {len(frames)} datasets ({total_rows:,} total rows)...")
    combined = pd.concat(frames, ignore_index=True)

    # Drop rows with empty/null text
    combined = combined[combined['text'].str.strip().str.len() > 3]

    # Apply severity labeling
    print("  Applying severity labels...")
    combined['severity'] = combined.apply(
        lambda row: determine_severity(row['text'], row['is_bullying']), axis=1
    )

    # Shuffle
    combined = combined.sample(frac=1, random_state=42).reset_index(drop=True)

    # Save
    os.makedirs(DATA_DIR, exist_ok=True)
    combined.to_csv(OUTPUT_PATH, index=False)

    # ─── Summary ─────────────────────────────────────────────────────────────
    print("\n" + "=" * 60)
    print("  LABEL DISTRIBUTIONS")
    print("=" * 60)

    print(f"\n  Total rows: {len(combined):,}")

    print("\n  is_bullying:")
    for val, cnt in combined['is_bullying'].value_counts().items():
        pct = cnt / len(combined) * 100
        print(f"    {val}: {cnt:,} ({pct:.1f}%)")

    print("\n  offense_type:")
    for val, cnt in combined['offense_type'].value_counts().items():
        pct = cnt / len(combined) * 100
        print(f"    {val}: {cnt:,} ({pct:.1f}%)")

    print("\n  severity:")
    for val, cnt in combined['severity'].value_counts().items():
        pct = cnt / len(combined) * 100
        print(f"    {val}: {cnt:,} ({pct:.1f}%)")

    print(f"\n  ✓ Saved to: {OUTPUT_PATH}")
    print("=" * 60 + "\n")

    return combined


if __name__ == "__main__":
    df = merge_datasets()
    print("Dataset ready for training!")
    print("Next step: python src/train_all.py")
