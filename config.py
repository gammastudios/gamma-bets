"""
Configuration settings for AFL Predictor
"""

# Prediction Model Weights
PREDICTION_WEIGHTS = {
    'home_advantage': 0.10,      # 10% home advantage
    'form_factor': 0.20,         # 20% weight for recent form
    'h2h_factor': 0.15,          # 15% weight for head-to-head
    'overall_factor': 0.55       # 55% weight for overall performance
}

# Venue Information
VENUES = {
    "MCG": {
        "name": "Melbourne Cricket Ground",
        "capacity": 100024,
        "surface": "Grass",
        "location": "Melbourne, VIC"
    },
    "Marvel Stadium": {
        "name": "Marvel Stadium",
        "capacity": 53459,
        "surface": "Synthetic",
        "location": "Melbourne, VIC"
    },
    "Adelaide Oval": {
        "name": "Adelaide Oval",
        "capacity": 53600,
        "surface": "Grass",
        "location": "Adelaide, SA"
    },
    "The Gabba": {
        "name": "The Gabba",
        "capacity": 42000,
        "surface": "Grass",
        "location": "Brisbane, QLD"
    },
    "Optus Stadium": {
        "name": "Optus Stadium",
        "capacity": 60500,
        "surface": "Grass",
        "location": "Perth, WA"
    },
    "SCG": {
        "name": "Sydney Cricket Ground",
        "capacity": 48000,
        "surface": "Grass",
        "location": "Sydney, NSW"
    },
    "GMHBA Stadium": {
        "name": "GMHBA Stadium",
        "capacity": 36000,
        "surface": "Grass",
        "location": "Geelong, VIC"
    },
    "Metricon Stadium": {
        "name": "Metricon Stadium",
        "capacity": 22500,
        "surface": "Grass",
        "location": "Gold Coast, QLD"
    },
    "Giants Stadium": {
        "name": "Giants Stadium",
        "capacity": 24000,
        "surface": "Grass",
        "location": "Sydney, NSW"
    },
    "Manuka Oval": {
        "name": "Manuka Oval",
        "capacity": 13550,
        "surface": "Grass",
        "location": "Canberra, ACT"
    }
}

# Team Home Venues
TEAM_VENUES = {
    "adelaide": ["Adelaide Oval"],
    "brisbane": ["The Gabba"],
    "carlton": ["MCG", "Marvel Stadium"],
    "collingwood": ["MCG", "Marvel Stadium"],
    "essendon": ["MCG", "Marvel Stadium"],
    "fremantle": ["Optus Stadium"],
    "geelong": ["GMHBA Stadium"],
    "gold_coast": ["Metricon Stadium"],
    "gws": ["Giants Stadium", "Manuka Oval"],
    "hawthorn": ["MCG", "Marvel Stadium"],
    "melbourne": ["MCG", "Marvel Stadium"],
    "north_melbourne": ["Marvel Stadium"],
    "port_adelaide": ["Adelaide Oval"],
    "richmond": ["MCG", "Marvel Stadium"],
    "st_kilda": ["Marvel Stadium"],
    "sydney": ["SCG", "Giants Stadium"],
    "west_coast": ["Optus Stadium"],
    "western_bulldogs": ["Marvel Stadium"]
}

# Data Sources (for future API integration)
DATA_SOURCES = {
    'historical_matches': 'data/matches.csv',
    'team_stats': 'data/team_stats.json',
    'form_data': 'data/form_data.json',
    'api_endpoint': 'https://api.example.com/afl',  # Placeholder
    'api_key': None  # Set your API key here
}

# Display Settings
DISPLAY_SETTINGS = {
    'table_format': 'grid',
    'decimal_places': 3,
    'percentage_format': True,
    'show_confidence': True,
    'show_factors': False  # Set to True to show prediction factors
}

# Model Settings
MODEL_SETTINGS = {
    'min_matches_for_prediction': 5,
    'form_window_size': 5,  # Last 5 matches for form calculation
    'h2h_window_size': 10,  # Last 10 matches for head-to-head
    'confidence_threshold': 0.6,  # Minimum confidence for prediction
    'random_seed': 42  # For reproducible results
} 