import requests

tests = [
    "You are so stupid and ugly, I hate you!",
    "Have a great day, hope you feel better soon!",
    "Kill yourself loser nobody likes you",
]

for t in tests:
    r = requests.post("http://localhost:5000/predict", json={"text": t})
    d = r.json()
    print(f"Text: {t[:50]}")
    print(f"  bullying={d.get('is_bullying')} | confidence={d.get('confidence')} | offense={d.get('offense_type')} | severity={d.get('severity')}")
    print()
