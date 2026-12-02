# access_sites.py
# official public access sites from the state environmental agencies (free ArcGIS APIs, no key)
# one request grabs a whole state's sites, then it's saved for a day, so there's no rate limit problem
import requests
import streamlit as st

CT_DEEP_URL = ("https://services1.arcgis.com/FjPcSmEFuDYlIdKC/arcgis/rest/services/"
               "Coastal_Access_Sites_Feature_Service/FeatureServer/0/query")
NY_DEC_URL = ("https://services6.arcgis.com/DZHaqZm9cxOD4CWM/ArcGIS/rest/services/"
              "MarineAccess/FeatureServer/0/query")


def is_yes(value):
    # the datasets store yes/no as text, so this handles "Yes", "Y", "TRUE", etc.
    return str(value).strip().lower() in {"yes", "y", "true", "1", "x"}


def ask_arcgis(url, fields):
    # standard ArcGIS query: give me every site, with these fields, in normal lat/lon
    params = {"where": "1=1", "outFields": fields, "returnGeometry": "true", "outSR": "4326", "f": "json"}
    data = requests.get(url, params=params, timeout=20).json()
    if "error" in data:
        raise ConnectionError(data["error"].get("message", "ArcGIS error"))
    return data.get("features", [])


def get_point(feature, lat_field, lon_field):
    # use the map geometry if it's there, otherwise the lat/lon columns
    geometry = feature.get("geometry") or {}
    attrs = feature.get("attributes", {})
    lat = geometry.get("y") or attrs.get(lat_field)
    lon = geometry.get("x") or attrs.get(lon_field)
    if lat is None or lon is None:
        return None, None
    return float(lat), float(lon)


@st.cache_data(ttl=86400)
def get_ct_access_sites():
    # CT DEEP coastal access sites, keeping the ones marked for fishing, piers, or boat ramps
    fields = ("SiteName,Town,Fee,Fishing,AccessPier,BoatLaunchRamp,Rocky,"
              "SandyBeachSignificant,ParkingDesc,Latitude,Longitude")
    sites = []
    for feature in ask_arcgis(CT_DEEP_URL, fields):
        a = feature.get("attributes", {})
        lat, lon = get_point(feature, "Latitude", "Longitude")
        if lat is None or not a.get("SiteName"):
            continue

        # figure out what kind of spot it is
        if is_yes(a.get("AccessPier")):
            kind = "Pier"
        elif is_yes(a.get("BoatLaunchRamp")):
            kind = "Boat ramp"
        elif is_yes(a.get("Rocky")):
            kind = "Rocky shore"
        elif is_yes(a.get("SandyBeachSignificant")):
            kind = "Beach"
        else:
            kind = "Shore access"

        details = [f"{kind} in {a.get('Town', 'CT')}"]
        if is_yes(a.get("Fishing")):
            details.append("marked for fishing")
        if a.get("ParkingDesc"):
            details.append(f"parking: {a['ParkingDesc']}")
        if a.get("Fee"):
            details.append(f"fee: {a['Fee']}")

        sites.append({
            "name": f"🏛️ {a['SiteName'].strip()}",
            "lat": lat,
            "lon": lon,
            "state": "CT",
            "kind": kind,
            "fishing": is_yes(a.get("Fishing")),
            "about": f"{', '.join(details)}. Source: CT DEEP.",
        })

    # keep the fishing-friendly ones. if the yes/no values come back in a format we don't expect,
    # don't throw everything away
    fishing_sites = [s for s in sites if s["fishing"] or s["kind"] in ("Pier", "Boat ramp")]
    return fishing_sites or sites


@st.cache_data(ttl=86400)
def get_ny_access_sites():
    # NY DEC marine waterway access sites on Long Island (boat launches and DEC access areas)
    sites = []
    for feature in ask_arcgis(NY_DEC_URL, "*"):
        a = feature.get("attributes", {})
        lat, lon = get_point(feature, "Lat", "Long")
        if lat is None or not a.get("Name"):
            continue

        kind = "Boat ramp" if is_yes(a.get("BoatLaunch")) else "Shore access"
        details = [f"{kind} on {a['Water_Body']}" if a.get("Water_Body") else kind]
        if a.get("Amenities"):
            details.append(str(a["Amenities"]).strip())
        if a.get("Parking"):
            details.append(f"parking: {a['Parking']}")

        sites.append({
            "name": f"🏛️ {a['Name'].strip()}",
            "lat": lat,
            "lon": lon,
            "state": "NY",
            "kind": kind,
            "about": f"{', '.join(details)}. Source: NY DEC.",
        })
    return sites
