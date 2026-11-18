# app.py
# Tide & Tackle: enter where you're fishing from, pick a nearby spot,
# then get the tides, conditions, and what to use
import datetime as dt

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from conditions import (build_tide_curve, fishing_score, get_marine, get_tide_extremes,
                        get_weather, moon_phase, wind_direction)
from fishing_data import MONTH_NAMES, REGULATION_LINKS, SPECIES, SPOTS
from location import distance_miles, find_location, find_osm_spots, get_tide_stations, nearest_station

st.set_page_config(page_title="Tide & Tackle", page_icon="🎣", layout="wide")

# session_state remembers which screen the user is on between clicks
for key in ["home", "matches", "spot"]:
    st.session_state.setdefault(key, None)


# ---------- button actions ----------
def set_home(place):
    st.session_state["home"] = place
    st.session_state["matches"] = None


def change_location():
    st.session_state["home"] = None
    st.session_state["spot"] = None


def pick_spot(spot):
    st.session_state["spot"] = spot


def back_to_spots():
    st.session_state["spot"] = None


def short_time(timestamp):
    # 06:05 AM -> 6:05 AM
    return timestamp.strftime("%I:%M %p").lstrip("0")


# ---------- screen 1: welcome ----------
def show_welcome():
    st.title("🎣 Tide & Tackle")
    st.subheader("Find the best saltwater fishing near you")
    st.write("Tell us where you're fishing from and we'll show the closest spots on Long Island and in "
             "Connecticut. Pick one to get the tides, weather, a go/no-go score, and exactly what to throw.")

    with st.form("search"):
        query = st.text_input("Where are you fishing from?", placeholder="Town or ZIP code, like Amityville or 11701")
        submitted = st.form_submit_button("Find spots 🎣")

    if submitted:
        query = query.strip()
        if len(query) < 2:
            st.error("Type a town or ZIP code first.")
            return
        try:
            matches = find_location(query)
        except Exception:
            st.error("Couldn't look up that location right now. Try again in a minute.")
            return
        if not matches:
            st.error(f"Couldn't find '{query}'. Try a nearby town or a ZIP code.")
        elif len(matches) == 1:
            set_home(matches[0])
            st.rerun()
        else:
            st.session_state["matches"] = matches

    # if a name matches more than one place (like Fairfield), let them pick the right one
    matches = st.session_state["matches"]
    if matches:
        choice = st.selectbox("We found a few places with that name. Which one?", range(len(matches)),
                              format_func=lambda i: matches[i]["label"])
        st.button("Use this location", on_click=set_home, args=(matches[choice],))


# ---------- screen 2: spots near you ----------
def build_spot_list(home, max_miles):
    # our hand-picked spots plus everything OpenStreetMap knows about nearby, closest first
    try:
        stations = get_tide_stations()
    except Exception:
        stations = []

    spots = []
    for name, spot in SPOTS.items():
        spots.append({"name": f"⭐ {name}", "curated": True, **spot})

    # only search 15, 30, or 50 miles out. moving the slider within a range reuses the saved results
    # instead of hitting OpenStreetMap again (their servers block apps that ask too often)
    search_radius = 15 if max_miles <= 15 else (30 if max_miles <= 30 else 50)
    try:
        osm_spots = find_osm_spots(home["lat"], home["lon"], search_radius)
    except Exception:
        osm_spots = []
        warn_col, retry_col = st.columns([4, 1])
        warn_col.info("OpenStreetMap's servers are busy right now, so only our ⭐ featured spots are showing. "
                      "Wait about 30 seconds and try again.")
        retry_col.button("🔄 Try again")

    seen_names = set()
    for spot in osm_spots:
        # skip repeats and anything sitting right on top of one of our featured spots
        if spot["name"] in seen_names:
            continue
        if any(distance_miles(spot["lat"], spot["lon"], s["lat"], s["lon"]) < 0.3 for s in spots if s.get("curated")):
            continue
        # saltwater only: keep spots within 4 miles of a NOAA tide station (drops inland lakes and ponds)
        station = nearest_station(spot["lat"], spot["lon"], stations, max_miles=4) if stations else None
        if stations and station is None:
            continue
        spot["state"] = station["state"] if station and station.get("state") in REGULATION_LINKS else guess_state(spot)
        seen_names.add(spot["name"])
        spots.append({"curated": False, **spot})

    for spot in spots:
        spot["miles"] = distance_miles(home["lat"], home["lon"], spot["lat"], spot["lon"])
    spots.sort(key=lambda s: s["miles"])
    return spots


def guess_state(spot):
    # backup if NOAA doesn't say: use whatever state the closest featured spot is in
    closest = min(SPOTS.values(), key=lambda s: distance_miles(spot["lat"], spot["lon"], s["lat"], s["lon"]))
    return closest["state"]


def show_spot_list():
    home = st.session_state["home"]
    st.title("🎣 Tide & Tackle")
    top_left, top_right = st.columns([4, 1])
    top_left.subheader(f"Spots near {home['label']}")
    top_right.button("📍 Change location", on_click=change_location)

    max_miles = st.slider("How far are you willing to drive? (miles)", 5, 50, 15, step=5)
    kinds = st.multiselect("Show me", ["⭐ Featured spots", "Piers", "Jetties & breakwaters",
                                       "Beaches (surfcasting)", "Boat ramps", "Other fishing spots"],
                           default=["⭐ Featured spots", "Piers", "Jetties & breakwaters",
                                    "Beaches (surfcasting)", "Other fishing spots"])

    with st.spinner("Finding spots near you..."):
        all_spots = build_spot_list(home, max_miles)

    # match each spot to the filter it falls under
    kind_to_filter = {"Pier": "Piers", "Breakwater": "Jetties & breakwaters", "Jetty": "Jetties & breakwaters",
                      "Beach (surfcasting)": "Beaches (surfcasting)", "Boat ramp": "Boat ramps"}
    nearby = []
    for spot in all_spots:
        group = "⭐ Featured spots" if spot["curated"] else kind_to_filter.get(spot.get("kind"), "Other fishing spots")
        if group in kinds and spot["miles"] <= max_miles:
            nearby.append(spot)

    if not nearby:
        st.info(f"Nothing within {max_miles} miles with those filters, so here are the 5 closest spots.")
        nearby = all_spots[:5]

    # map with you in red, featured spots in gold, and the rest in blue
    map_points = [{"lat": home["lat"], "lon": home["lon"], "color": "#e63946", "size": 350}]
    for spot in nearby:
        map_points.append({"lat": spot["lat"], "lon": spot["lon"],
                           "color": "#f4a261" if spot["curated"] else "#4dabf7", "size": 200})
    st.map(pd.DataFrame(map_points), latitude="lat", longitude="lon", color="color", size="size")
    st.caption(f"🔴 You  🟠 Featured spots  🔵 Spots from OpenStreetMap · {len(nearby)} spots found. "
               "Distances are straight-line miles, not driving distance.")

    for rank, spot in enumerate(nearby[:40], start=1):
        with st.container(border=True):
            info_col, button_col = st.columns([4, 1])
            info_col.markdown(f"**{rank}. {spot['name']}** ({spot['state']}) · **{spot['miles']:.1f} mi**")
            info_col.caption(spot["about"])
            button_col.button("Fish here →", key=f"pick_{rank}_{spot['name']}", on_click=pick_spot, args=(spot,))
    if len(nearby) > 40:
        st.caption(f"Showing the 40 closest of {len(nearby)} spots. Lower the distance to narrow it down.")


# ---------- screen 3: everything about the spot ----------
def load_tides(spot, day):
    # use the closest NOAA tide station, and fall back to the main station if that doesn't work
    try:
        station = nearest_station(spot["lat"], spot["lon"], get_tide_stations())
    except Exception:
        station = None

    if station:
        try:
            return get_tide_extremes(station["id"], day), f"{station['name']} ({station['miles']:.1f} mi from the spot)"
        except Exception:
            pass
    if "station" in spot:
        return get_tide_extremes(spot["station"], day), f"NOAA station {spot['station']}"
    raise ValueError("No tide station near this spot")


def show_spot_details():
    home = st.session_state["home"]
    spot = st.session_state["spot"]
    miles_away = distance_miles(home["lat"], home["lon"], spot["lat"], spot["lon"])

    st.button("← Back to spots", on_click=back_to_spots)
    st.title(spot["name"])
    st.caption(f"📍 {miles_away:.1f} miles from {home['label']} · {spot['about']}")

    # sidebar inputs for the trip
    st.sidebar.header("Plan Your Trip")
    today = dt.date.today()
    day = st.sidebar.date_input("Day", value=today, min_value=today, max_value=today + dt.timedelta(days=6),
                                help="Forecasts go out 7 days")
    in_season_only = st.sidebar.checkbox("Only show fish that are around this month", value=True)
    species_options = [name for name, info in SPECIES.items() if day.month in info["months"] or not in_season_only]
    if not species_options:
        st.sidebar.info("Not much is around this month, so showing every species.")
        species_options = list(SPECIES)
    target = st.sidebar.selectbox("Target species", species_options)

    tab_conditions, tab_tackle, tab_season = st.tabs(["🌊 Conditions", "🪝 Tackle Guide", "📅 Season Calendar"])
    with tab_conditions:
        show_conditions(spot, day)
    with tab_tackle:
        show_tackle(target, day, spot)
    with tab_season:
        show_season_calendar()


def show_conditions(spot, day):
    try:
        tides, station_label = load_tides(spot, day)
        tide_curve = build_tide_curve(tides, day)
        todays_tides = tides[tides["time"].dt.date == day]
    except Exception:
        tides = None
        st.warning("Couldn't load tide data from NOAA right now. Try again in a minute.")

    try:
        hourly, sunrise, sunset = get_weather(spot["lat"], spot["lon"], day)
        daylight = hourly[(hourly["time"] >= sunrise) & (hourly["time"] <= sunset)]
    except Exception:
        hourly = None
        st.warning("Couldn't load the weather forecast right now. Try again in a minute.")

    try:
        water_temp, waves = get_marine(spot["lat"], spot["lon"], day)
    except Exception:
        water_temp, waves = None, None

    moon_name, moon_light = moon_phase(day)

    if hourly is not None:
        score, verdict, reasons = fishing_score(
            daylight_wind=daylight["wind_speed_10m"].mean(),
            max_gust=daylight["wind_gusts_10m"].max(),
            rain_chance=daylight["precipitation_probability"].max(),
            moon_name=moon_name,
            tide_changes=list(todays_tides["time"]) if tides is not None else None,
            sunrise=sunrise,
            sunset=sunset,
        )
        st.subheader(f"Should I go? {verdict} ({score}/100)")
        for reason in reasons:
            st.write(reason)

        midday = hourly.iloc[12]
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Air temp", f"{hourly['temperature_2m'].min():.0f}–{hourly['temperature_2m'].max():.0f}°F")
        c2.metric("Wind (midday)", f"{midday['wind_speed_10m']:.0f} mph {wind_direction(midday['wind_direction_10m'])}")
        c3.metric("Rain chance", f"{daylight['precipitation_probability'].max():.0f}%")
        c4.metric(f"Moon ({moon_light:.0%} lit)", moon_name)

        c5, c6, c7, c8 = st.columns(4)
        c5.metric("Sunrise", short_time(sunrise))
        c6.metric("Sunset", short_time(sunset))
        c7.metric("Water temp", f"{water_temp:.0f}°F" if water_temp else "N/A")
        c8.metric("Waves", f"{waves:.1f} ft" if waves else "N/A")

    if tides is not None:
        st.subheader("Tide Chart")
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=tide_curve["time"], y=tide_curve["height"], mode="lines",
                                 line=dict(width=3), fill="tozeroy"))
        labels = [f"{kind} {height:.1f} ft<br>{short_time(time)}"
                  for kind, height, time in zip(todays_tides["type"], todays_tides["height"], todays_tides["time"])]
        fig.add_trace(go.Scatter(x=todays_tides["time"], y=todays_tides["height"], mode="markers+text",
                                 marker=dict(size=10), text=labels, textposition="top center"))
        fig.update_layout(height=380, showlegend=False, yaxis_title="Height (ft above MLLW)",
                          margin=dict(l=10, r=10, t=30, b=10))
        st.plotly_chart(fig)
        st.caption(f"Tides from NOAA: {station_label}")

        table = pd.DataFrame({
            "Tide": todays_tides["type"],
            "Time": todays_tides["time"].apply(short_time),
            "Height (ft)": todays_tides["height"].round(1),
        })
        st.dataframe(table, hide_index=True)


def show_tackle(target, day, spot):
    fish = SPECIES[target]
    month = MONTH_NAMES[day.month - 1]
    st.subheader(f"How to catch {target}")
    if day.month in fish["peak"]:
        st.success(f"🔥 {month} is peak season for {target}.")
    elif day.month in fish["months"]:
        st.info(f"{target} are around in {month}, but it's not peak season.")
    else:
        st.warning(f"{target} usually aren't around in {month}. Tough odds.")

    left, right = st.columns(2)
    with left:
        st.markdown("**🎣 Lures**")
        for lure in fish["lures"]:
            st.write(f"- {lure}")
        st.markdown("**🦀 Bait**")
        for bait in fish["bait"]:
            st.write(f"- {bait}")
    with right:
        st.markdown(f"**🪝 Rig:** {fish['rig']}")
        st.markdown(f"**🧠 Technique:** {fish['technique']}")
        st.markdown(f"**🌊 Best tide:** {fish['best_tide']}")

    st.caption(f"Size limits, bag limits, and seasons change every year. "
               f"[Check the official {spot['state']} regulations]({REGULATION_LINKS[spot['state']]}) before keeping anything.")


def show_season_calendar():
    st.subheader("What's around each month")
    st.caption("🔥 = peak, ✅ = around, blank = usually gone. This is when fish are in the area, not the legal season.")
    calendar = []
    for name, info in SPECIES.items():
        row = {"Species": name}
        for number, month in enumerate(MONTH_NAMES, start=1):
            row[month] = "🔥" if number in info["peak"] else ("✅" if number in info["months"] else "")
        calendar.append(row)
    st.dataframe(calendar, hide_index=True)


# ---------- show the right screen ----------
if st.session_state["home"] is None:
    show_welcome()
elif st.session_state["spot"] is None:
    show_spot_list()
else:
    show_spot_details()

st.divider()
st.caption("Tides: NOAA Tides & Currents. Weather, marine data, and location search: Open-Meteo. "
           "Spot locations: ⭐ hand-picked plus © OpenStreetMap contributors. "
           "The fishing score is a rough guide, not a guarantee. Always check the marine forecast before heading out.")
