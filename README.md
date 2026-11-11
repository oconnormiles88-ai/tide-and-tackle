Tide & Tackle
Student Name

Miles O'Connor

App Description

Tide & Tackle is a Streamlit app for planning saltwater fishing trips on Long Island and in Connecticut. The user picks a fishing spot, a day in the next week, and a target species. The app pulls that day's tide predictions from NOAA and the weather and marine forecast from Open-Meteo, calculates the moon phase, and combines them into a "Should I go?" score with the reasons behind it. It also shows how to catch the selected fish (lures, bait, rig, technique, and best tide), whether that fish is in season, and links to the official state regulations.

Intended Users

Recreational shore and boat anglers fishing Long Island Sound and the South Shore of Long Island, from beginners who don't know what to use to regular anglers who want their tides, weather, and tackle info in one place.

How to Run
pip install -r requirements.txt
streamlit run app.py

No API keys are needed. Both data sources are free and public.

Current Features (Implemented)
Trip inputs: fishing spot dropdown, day picker (next 7 days), in-season filter checkbox, and target species dropdown
Tide chart: high and low tides from the NOAA Tides & Currents API, drawn as a smooth curve with labeled highs and lows, plus a tide table
Conditions: air temperature, wind speed and direction, rain chance, sunrise and sunset, water temperature, and wave height
Moon phase: calculated in Python, with the percent illuminated
"Should I go?" score: a 0–100 score with a Go / Maybe / Skip verdict based on wind, gusts, rain, moon phase, and whether a tide change lines up with dawn or dusk. Each reason is listed so the user knows why
Tackle guide: lures, bait, rig, technique, and best tide for 7 species (striped bass, bluefish, fluke, black sea bass, porgy, blackfish, weakfish), plus whether it's peak season for the chosen day
Season calendar: a month-by-month table of when each species is usually around
Regulation links: links to the official NY DEC or CT DEEP rules depending on the spot
Planned Features (Final Version)
Catch log saved to a database (species, size, spot, lure, and tide when caught)
Map of fishing spots with markers
More spots, including more South Shore and Connecticut locations
Best fishing windows for the day highlighted right on the tide chart
Show the user's own catch history next to the conditions so they can see what works
Deploy the app online with Streamlit Community Cloud
Code Structure
File	What it does
app.py	The Streamlit page: inputs, tabs, charts, and tables
conditions.py	API calls for tides and weather, the tide curve, moon phase, and the fishing score
fishing_data.py	Spots, species info, tackle, season months, and regulation links
Data Sources
Tides: NOAA Tides & Currents API — https://api.tidesandcurrents.noaa.gov/api/prod/
Weather and marine forecast: Open-Meteo — https://open-meteo.com/
Charts: Plotly — https://plotly.com/python/
Regulations: NY DEC and CT DEEP