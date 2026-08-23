import requests


# =========================================================
# MADHYA PRADESH CITY COORDINATES
# =========================================================

CITY_COORDINATES = {

    "Bhopal": (23.2599, 77.4126),

    "Indore": (22.7196, 75.8577),

    "Ujjain": (23.1765, 75.7885),

    "Gwalior": (26.2183, 78.1828),

    "Jabalpur": (23.1815, 79.9864),

    "Khajuraho": (24.8318, 79.9199),

    "Pachmarhi": (22.4675, 78.4331),

    "Sanchi": (23.4870, 77.7397),

    "Orchha": (25.3519, 78.6403),

    "Mandu": (22.3667, 75.3833),

    "Kanha": (22.3347, 80.6115),

    "Bandhavgarh": (23.6850, 81.0295),

    "Pench": (21.7600, 79.2800)
}


# =========================================================
# GET REAL ROAD ROUTE
# =========================================================

def get_route(source, destination):

    if source not in CITY_COORDINATES:

        raise ValueError(
            f"Coordinates not found for {source}"
        )


    if destination not in CITY_COORDINATES:

        raise ValueError(
            f"Coordinates not found for {destination}"
        )


    source_lat, source_lon = CITY_COORDINATES[source]

    destination_lat, destination_lon = CITY_COORDINATES[destination]


    # OSRM expects:
    # longitude,latitude

    url = (
        "https://router.project-osrm.org/"
        "route/v1/driving/"
        f"{source_lon},{source_lat};"
        f"{destination_lon},{destination_lat}"
    )


    params = {

        "overview": "full",

        "geometries": "geojson"
    }


    response = requests.get(
        url,
        params=params,
        timeout=30
    )


    response.raise_for_status()


    data = response.json()


    if data.get("code") != "Ok":

        raise RuntimeError(
            "Unable to find road route."
        )


    routes = data.get("routes", [])


    if not routes:

        raise RuntimeError(
            "No route found."
        )


    route = routes[0]


    distance_km = route["distance"] / 1000

    duration_minutes = route["duration"] / 60


    return {

        "distance_km": round(
            distance_km,
            1
        ),

        "duration_minutes": round(
            duration_minutes
        ),

        "geometry": route["geometry"]
    }


# =========================================================
# FORMAT TRAVEL TIME
# =========================================================

def format_duration(minutes):

    hours = int(minutes // 60)

    remaining_minutes = int(
        minutes % 60
    )


    if hours == 0:

        return f"{remaining_minutes} min"


    if remaining_minutes == 0:

        return f"{hours} hr"


    return (
        f"{hours} hr "
        f"{remaining_minutes} min"
    )