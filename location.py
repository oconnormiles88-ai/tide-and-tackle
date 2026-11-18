# location.py
# turns a town or ZIP into coordinates, finds fishing spots around it, measures distances,
# and finds the closest NOAA tide station
import math

import requests
import streamlit as st

GEOCODE_URL = "https://geocoding-api.open-meteo.com/v1/search"
STATIONS_URL = "https://api.tidesandcurrents.noaa.gov/mdapi/prod/webapi/stations.json"
# the main OpenStreetMap server gets overloaded a lot, so these are backups to try in order
OVERPASS_SERVERS = [
    "https://overpass-api.de/api/interpreter",
    "https://overpass.private.coffee/api/interpreter",
    "https://maps.mail.ru/osm/tools/overpass/api/interpreter",
]
NEARBY_STATES = {"New York", "Connecticut", "New Jersey", "Rhode Island"}
HEADERS = {"User-Agent": "TideAndTackle/1.0 (DATA 4000 student project)"}

# what each kind of OpenStreetMap spot is called in the app
SPOT_TYPES = {
    ("leisure", "fishing"): ("🎣", "Fishing spot"),
    ("man_made", "pier"): ("🪵", "Pier"),
    ("man_made", "breakwater"): ("🪨", "Breakwater"),
    ("man_made", "groyne"): ("🪨", "Jetty"),
    ("leisure", "slipway"): ("🚤", "Boat ramp"),
    ("natural", "beach"): ("🏖️", "Beach (surfcasting)"),
}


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
def find_osm_spots(lat, lon, radius_miles):
    # asks OpenStreetMap for piers, jetties, beaches, boat ramps, and marked fishing spots around the user
    meters = int(radius_miles * 1609)
    around = f"(around:{meters},{lat},{lon})"
    query = f"""
    [out:json][timeout:25];
    (
      nwr["leisure"="fishing"]{around};
      nwr["fishing"="yes"]{around};
      nwr["man_made"="pier"]["name"]{around};
      nwr["man_made"="breakwater"]{around};
      nwr["man_made"="groyne"]["name"]{around};
      nwr["leisure"="slipway"]["name"]{around};
      nwr["natural"="beach"]["name"]{around};
    );
    out center tags;
    """
    data = ask_overpass(query)

    spots = []
    for item in data.get("elements", []):
        tags = item.get("tags", {})
        # skip private docks and anything we can't place on a map
        if tags.get("access") in ("private", "no"):
            continue
        spot_lat = item.get("lat") or item.get("center", {}).get("lat")
        spot_lon = item.get("lon") or item.get("center", {}).get("lon")
        if spot_lat is None or spot_lon is None:
            continue

        icon, kind = "🎣", "Fishing spot"
        for (key, value), label in SPOT_TYPES.items():
            if tags.get(key) == value:
                icon, kind = label
                break

        name = tags.get("name", f"Unnamed {kind.split(' (')[0].lower()}")
        spots.append({"name": f"{icon} {name}", "lat": spot_lat, "lon": spot_lon,
                      "about": f"{kind} from OpenStreetMap.", "kind": kind})
    return spots


def ask_overpass(query):
    # tries each server until one actually answers. busy servers send back 429/504 or an error page
    for server in OVERPASS_SERVERS:
        try:
            response = requests.post(server, data={"data": query}, headers=HEADERS, timeout=30)
            if response.status_code != 200:
                continue
            data = response.json()
            # a server that ran out of time sends a "remark" with no results, so try the next one
            if "elements" in data and not (data.get("remark") and not data["elements"]):
                return data
        except Exception:
            continue
    raise ConnectionError("Every OpenStreetMap server was busy")


@st.cache_data(ttl=86400)
def get_tide_stations():
    # every NOAA station that has tide predictions, trimmed down to the NY / CT / NJ area
    data = requests.get(STATIONS_URL, params={"type": "tidepredictions"}, timeout=20).json()
    stations = data.get("stations") or data.get("stationList") or []
    local = []
    for s in stations:
        lat, lon = float(s["lat"]), float(s["lng"])
        if 40.3 <= lat <= 41.6 and -74.3 <= lon <= -71.7:
            local.append({"id": s["id"], "name": s["name"], "lat": lat, "lon": lon, "state": s.get("state", "")})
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
