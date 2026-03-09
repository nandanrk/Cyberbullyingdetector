import pandas as pd

base = 'D:/wallpapers/data set  for cyberbullying system/'
files = {
    'aggression': 'aggression_parsed_dataset.csv',
    'attack': 'attack_parsed_dataset.csv',
    'kaggle': 'kaggle_parsed_dataset.csv',
    'toxicity': 'toxicity_parsed_dataset.csv',
    'twitter': 'twitter_parsed_dataset.csv',
    'twitter_racism': 'twitter_racism_parsed_dataset.csv',
    'twitter_sexism': 'twitter_sexism_parsed_dataset.csv',
    'youtube': 'youtube_parsed_dataset.csv'
}

for name, f in files.items():
    df = pd.read_csv(base + f)
    counts = df['oh_label'].value_counts().to_dict()
    print(f"{name}: {len(df)} rows | oh_label: {counts}")
