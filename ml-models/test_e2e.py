import requests

# First login to get token
login = requests.post("http://localhost:4000/api/auth/login", json={
    "email": "test@test.com",
    "password": "test1234"
})

if login.status_code != 200:
    # Register new user
    reg = requests.post("http://localhost:4000/api/auth/register", json={
        "name": "Test User",
        "email": "test@test.com",
        "password": "test1234"
    })
    print("Register:", reg.status_code, reg.json())
    token = reg.json().get("token")
else:
    token = login.json().get("token")
    print("Login: OK, token obtained")

if not token:
    print("Could not get token, aborting")
    exit(1)

# Now test the analyze endpoint
headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}

texts = [
    "You are so stupid and ugly, I hate you!",
    "Have a great day! Hope you feel better soon.",
    "Kill yourself loser nobody likes you",
]

for text in texts:
    r = requests.post("http://localhost:4000/api/analyze",
                      json={"text": text}, headers=headers)
    d = r.json()
    print(f"\nText: {text[:50]}")
    print(f"  Status: {r.status_code}")
    print(f"  bullying={d.get('is_bullying')} | confidence={d.get('confidence')} | offense={d.get('offense_type')} | severity={d.get('severity')}")
    if d.get('recommendations'):
        print(f"  recommendations={d['recommendations'][:2]}")
