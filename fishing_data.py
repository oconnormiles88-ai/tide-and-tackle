# fishing_data.py
# all the fishing knowledge the app runs on: spots, species, and tackle
# kept in its own file so app.py stays clean and this is easy to add to later

# each spot has a NOAA tide station (for tides) and a lat/lon (for weather)
SPOTS = {
    "Fire Island Inlet / Captree (South Shore, NY)": {
        "station": "8515228",
        "lat": 40.633,
        "lon": -73.293,
        "state": "NY",
        "about": "Fast inlet current, bridges, and sod banks. Classic striper and blue spot on both tides.",
    },
    "Montauk Point (East End, NY)": {
        "station": "8510560",
        "lat": 41.071,
        "lon": -71.857,
        "state": "NY",
        "about": "Rocks, rips, and big surf. The fall run here is legendary, but watch the wind.",
    },
    "Kings Point (Western LI Sound, NY)": {
        "station": "8516945",
        "lat": 40.810,
        "lon": -73.765,
        "state": "NY",
        "about": "Rocky shoreline and points in the western Sound. Good for blackfish, porgies, and bass.",
    },
    "Penfield Reef, Fairfield (CT)": {
        "station": "8467150",
        "lat": 41.124,
        "lon": -73.233,
        "state": "CT",
        "about": "Long rocky reef off Fairfield. Walkable at low tide, so watch the incoming tide.",
    },
    "Lighthouse Point, New Haven (CT)": {
        "station": "8465705",
        "lat": 41.249,
        "lon": -72.904,
        "state": "CT",
        "about": "Rocks and breakwaters at the mouth of New Haven Harbor. Easy shore access.",
    },
}

# months = when they're usually around locally (1 = Jan). NOT the legal season, check regs for that
SPECIES = {
    "Striped Bass": {
        "months": [4, 5, 6, 7, 8, 9, 10, 11, 12],
        "peak": [5, 6, 10, 11],
        "lures": ["Bucktail jig with a pork rind or soft trailer", "Swimming plug (SP Minnow style)", "Topwater popper or pencil popper", "Soft plastic paddletail"],
        "bait": ["Bunker chunks", "Live eels (best at night)", "Clams"],
        "rig": "Fish-finder slider rig with a circle hook. Circle hooks are required when bait fishing for stripers.",
        "technique": "Fish moving water around rips, points, and inlets. Dawn, dusk, and night are best. Slow your retrieve when the water's cold.",
        "best_tide": "Moving tide, especially the first few hours of the outgoing",
    },
    "Bluefish": {
        "months": [5, 6, 7, 8, 9, 10],
        "peak": [7, 8, 9],
        "lures": ["Metal casting spoon (Kastmaster or Hopkins)", "Diamond jig", "Topwater popper"],
        "bait": ["Bunker chunks", "Mackerel strips"],
        "rig": "Use a short wire or heavy mono leader. Their teeth cut regular line.",
        "technique": "Look for birds diving and bait jumping, then throw metal into it. A fast retrieve usually works best.",
        "best_tide": "Any moving tide",
    },
    "Fluke (Summer Flounder)": {
        "months": [5, 6, 7, 8, 9],
        "peak": [6, 7, 8],
        "lures": ["Bucktail jig tipped with a Gulp! strip", "Fluke rig with a teaser"],
        "bait": ["Squid strips", "Killies (mummichogs)", "Spearing"],
        "rig": "High-low fluke rig or a bucktail with a teaser above it.",
        "technique": "Drift over sandy bottom and channel edges. Bounce the jig along the bottom and give them a second before setting the hook.",
        "best_tide": "Moving tide for a steady drift",
    },
    "Black Sea Bass": {
        "months": [6, 7, 8, 9, 10, 11],
        "peak": [7, 8, 9, 10],
        "lures": ["Diamond jig", "Small bucktail with a Gulp! trailer", "Slow-pitch jig"],
        "bait": ["Clams", "Squid strips"],
        "rig": "High-low rig with 2 hooks.",
        "technique": "Fish over structure like wrecks, rock piles, and reefs. Drop to the bottom and reel up a few cranks.",
        "best_tide": "Slower moving tide so you can hold bottom",
    },
    "Porgy (Scup)": {
        "months": [5, 6, 7, 8, 9, 10],
        "peak": [6, 7, 8, 9],
        "lures": ["Small jig tipped with clam"],
        "bait": ["Clam strips", "Sandworms", "Squid"],
        "rig": "High-low rig with small beak hooks (#1 to #4).",
        "technique": "Fish rocky or hard bottom. They nibble fast, so set the hook on a solid tap.",
        "best_tide": "Any tide, easy fish for beginners",
    },
    "Blackfish (Tautog)": {
        "months": [4, 5, 10, 11, 12],
        "peak": [10, 11],
        "lures": ["Blackfish jig tipped with crab"],
        "bait": ["Green crabs", "Asian crabs", "Fiddler crabs"],
        "rig": "Single-hook blackfish rig or a jig. Expect to lose some rigs in the rocks.",
        "technique": "Fish tight to rocks, jetties, and wrecks. Wait for the second tap, then set hard and pull them away from the rocks.",
        "best_tide": "Slack tide and the slower part of the tide",
    },
    "Weakfish": {
        "months": [5, 6, 7, 8, 9],
        "peak": [5, 6],
        "lures": ["Soft plastic jerkbait", "Small bucktail"],
        "bait": ["Squid strips", "Peeler crab"],
        "rig": "Light jig head or a simple bottom rig. Light tackle is plenty.",
        "technique": "Fish channel edges at dusk and at night. They have soft mouths, so don't set the hook too hard.",
        "best_tide": "Moving tide at dusk",
    },
}

REGULATION_LINKS = {
    "NY": "https://dec.ny.gov/things-to-do/saltwater-fishing/recreational-fishing-regulations",
    "CT": "https://portal.ct.gov/deep/fishing/saltwater-fishing-guide/species-regulations",
}

MONTH_NAMES = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
