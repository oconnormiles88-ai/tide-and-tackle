# fishing_data.py
# all the fishing knowledge the app runs on: spots, species, and tackle
# kept in its own file so app.py stays clean and this is easy to add to later

# every spot has a lat/lon (for distance and weather). the app uses the closest NOAA tide station,
# and "station" is a backup main NOAA station in case that lookup doesn't work
SPOTS = {
    # ---- South Shore, Long Island ----
    "Tanner Park, Copiague": {"lat": 40.660, "lon": -73.395, "state": "NY", "station": "8515228",
        "about": "Calm Great South Bay park right by Amityville. Fluke, porgies, and snapper blues in summer."},
    "Gilgo Beach": {"lat": 40.617, "lon": -73.385, "state": "NY", "station": "8515228",
        "about": "Open ocean beach with a quieter crowd. Surfcast for bass and blues in the fall."},
    "Captree / Fire Island Inlet": {"lat": 40.633, "lon": -73.293, "state": "NY", "station": "8515228",
        "about": "Fast inlet current, bridges, and sod banks. Classic striper and blue spot on both tides."},
    "Robert Moses Field 5": {"lat": 40.625, "lon": -73.260, "state": "NY", "station": "8515228",
        "about": "Big ocean surf beach on Fire Island. Fall bass and blues blitz here."},
    "Jones Beach West End Jetties": {"lat": 40.588, "lon": -73.545, "state": "NY", "station": "8515228",
        "about": "Rock jetties at Jones Inlet. Blackfish on the rocks, bass in the current."},
    "Point Lookout": {"lat": 40.590, "lon": -73.580, "state": "NY", "station": "8515228",
        "about": "Jetties and inlet water across from Jones Beach. Bass, blues, and blackfish."},
    "Moriches Inlet": {"lat": 40.765, "lon": -72.753, "state": "NY", "station": "8510560",
        "about": "Jetties with strong current. Bass and blues in season, fluke in the bay."},
    "Shinnecock Inlet": {"lat": 40.840, "lon": -72.476, "state": "NY", "station": "8510560",
        "about": "Deep inlet with long jetties. One of the best fall striper spots on the island."},
    "Montauk Point": {"lat": 41.071, "lon": -71.857, "state": "NY", "station": "8510560",
        "about": "Rocks, rips, and big surf. The fall run here is legendary, but watch the wind."},
    # ---- North Shore, Long Island and NYC ----
    "Orient Point": {"lat": 41.160, "lon": -72.240, "state": "NY", "station": "8461490",
        "about": "Strong rips at the tip of the North Fork. Bass, blues, and porgies."},
    "Mattituck Inlet": {"lat": 41.015, "lon": -72.565, "state": "NY", "station": "8465705",
        "about": "Jetties on the Sound. Porgies and sea bass in summer, blackfish in fall."},
    "Port Jefferson Harbor": {"lat": 40.965, "lon": -73.075, "state": "NY", "station": "8465705",
        "about": "Harbor mouth and beaches. Good for bass, blues, and porgies."},
    "Eatons Neck / Northport": {"lat": 40.950, "lon": -73.400, "state": "NY", "station": "8467150",
        "about": "Rocky points and moving water. Blackfish and bass around the rocks."},
    "Oyster Bay / Centre Island": {"lat": 40.910, "lon": -73.520, "state": "NY", "station": "8516945",
        "about": "Protected harbor with rocky edges. Porgies, blackfish, and bass."},
    "Kings Point": {"lat": 40.810, "lon": -73.765, "state": "NY", "station": "8516945",
        "about": "Rocky shoreline in the western Sound. Good for blackfish, porgies, and bass."},
    "Breezy Point Jetty": {"lat": 40.553, "lon": -73.935, "state": "NY", "station": "8531680",
        "about": "Long rock jetty at the edge of New York Harbor. Bass, blues, and blackfish."},
    # ---- Connecticut ----
    "Calf Pasture Beach, Norwalk": {"lat": 41.085, "lon": -73.390, "state": "CT", "station": "8467150",
        "about": "Beach next to the Norwalk Islands. Bass, blues, and porgies."},
    "Compo Beach, Westport": {"lat": 41.110, "lon": -73.345, "state": "CT", "station": "8467150",
        "about": "Jetties and a rocky point. Easy shore spot for bass and blues."},
    "Penfield Reef, Fairfield": {"lat": 41.124, "lon": -73.233, "state": "CT", "station": "8467150",
        "about": "Long rocky reef off Fairfield. Walkable at low tide, so watch the incoming tide."},
    "Seaside Park, Bridgeport": {"lat": 41.152, "lon": -73.210, "state": "CT", "station": "8467150",
        "about": "Seawall and breakwater fishing. Bass, blues, and blackfish."},
    "Stratford Point": {"lat": 41.152, "lon": -73.105, "state": "CT", "station": "8467150",
        "about": "Mouth of the Housatonic River. Big tidal current and great bass fishing."},
    "Lighthouse Point, New Haven": {"lat": 41.249, "lon": -72.904, "state": "CT", "station": "8465705",
        "about": "Rocks and breakwaters at the mouth of New Haven Harbor. Easy shore access."},
    "Hammonasset Beach": {"lat": 41.258, "lon": -72.555, "state": "CT", "station": "8465705",
        "about": "State park with a rocky point (Meigs Point). Bass, blues, and blackfish."},
    "Waterford Beach / Niantic": {"lat": 41.305, "lon": -72.140, "state": "CT", "station": "8461490",
        "about": "Rocky eastern Connecticut shoreline. Blackfish and bass country."},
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
