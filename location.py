# location.py
# turns a town or ZIP into coordinates, measures distances, and finds the closest NOAA tide station
import math

import requests
import streamlit as st

GEOCODE_URL = "https://geocoding-api.open-meteo.com/v1/search"
STATIONS_URL = "https://api.tidesandcurrents.noaa.gov/mdapi/prod/webapi/stations.json"
NEARBY_STATES = {"New York", "Connecticut", "New Jersey", "Rhode Island"}


@st.cache_data(ttl=86400)
def find_location(query):
    # looks up a town name or ZIP code and returns matching places with their coordinates
    params = {"name": query, "count": 10, "language": "en", "format": "json", "countryCode": "US"}
    data = requests.get(GEOCODE_URL, params=params, timeout=15).json()
    results = data.get("results", [])

    # put NY/CT/NJ/RI matches first since that's where the spots are (there are a lot of Fairfields)
    results.sort(key=lambda place: place.get("admin1") not in NEARBY_STATES)

    places = []
    for place in results:
        label = f"{place['name']}, {place.get('admin1', '')}"
        if place.get("admin2"):
            label += f" ({place['admin2']})"
        places.append({"label": label, "lat": place["latitude"], "lon": place["longitude"]})
    return places


def distance_miles(lat1, lon1, lat2, lon2):
    # straight-line distance between two points on the earth (haversine formula)
    earth_radius = 3958.8
    lat1, lon1, lat2, lon2 = map(math.radians, [lat1, lon1, lat2, lon2])
    a = (math.sin((lat2 - lat1) / 2) ** 2
         + math.cos(lat1) * math.cos(lat2) * math.sin((lon2 - lon1) / 2) ** 2)
    return 2 * earth_radius * math.asin(math.sqrt(a))


@st.cache_data(ttl=86400)
def get_tide_stations():
    # every NOAA station that has tide predictions, trimmed down to the NY / CT area
    data = requests.get(STATIONS_URL, params={"type": "tidepredictions"}, timeout=20).json()
    stations = data.get("stations") or data.get("stationList") or []
    local = []
    for s in stations:
        lat, lon = float(s["lat"]), float(s["lng"])
        if 40.3 <= lat <= 41.6 and -74.3 <= lon <= -71.7:
            local.append({"id": s["id"], "name": s["name"], "lat": lat, "lon": lon})
    return local


def nearest_station(lat, lon, stations, max_miles=12):
    # closest tide station to a spot. returns None if nothing is close enough
    best, best_miles = None, max_miles
    for s in stations:
        miles = distance_miles(lat, lon, s["lat"], s["lon"])
        if miles < best_miles:
            best, best_miles = s, miles
    if best is None:
        return None
    return {**best, "miles": best_miles}
