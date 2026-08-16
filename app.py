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

def calculate_cab_fare(distance, cab_type):
    rates = {
        "Sedan": {
            "base_fare": 300,
            "per_km": 14
        },
        "SUV": {
            "base_fare": 500,
            "per_km": 18
        },
        "Luxury": {
            "base_fare": 1000,
            "per_km": 25
        }
    }

    if cab_type not in rates:
        return None

    base_fare = rates[cab_type]["base_fare"]
    per_km = rates[cab_type]["per_km"]

    fare = base_fare + (distance * per_km)

    return fare

distance = 350
cab_type = "SUV"

fare = calculate_cab_fare(distance, cab_type)

print("=" * 40)
print("🚕 CAB FARE ESTIMATE")
print("=" * 40)
print(f"Distance : {distance} KM")
print(f"Cab Type : {cab_type}")
print(f"Fare     : ₹{fare}")