import json

with open("Data/tourist_places.json", "r") as file:
    places = json.load(file)

print("🌄 Welcome to MP YatraAI")
print("=" * 40)

for place in places:
    print(f"📍 {place['name']}")
    print(f"   City: {place['city']}")
    print(f"   Category: {place['category']}")
    print()