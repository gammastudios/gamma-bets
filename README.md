# AFL Win Probability Predictor

A machine learning tool designed to predict the probability of Australian Rules Football (AFL) teams winning matches based on historical data, team performance metrics, and various statistical factors.

## What is Australian Rules Football (AFL)?

Australian Rules Football, commonly known as "AFL" (Australian Football League), is Australia's most popular spectator sport. It's a unique football code that combines elements of soccer, rugby, and Gaelic football, played on an oval field with 18 players per team on the field at any time.

### Key Features of AFL:
- **Field**: Oval-shaped field, typically 135-185 meters long and 110-155 meters wide
- **Scoring**: 
  - Goals (6 points): Kicked between the two tall goal posts
  - Behinds (1 point): Kicked between a goal post and behind post, or touched by opposition
- **Duration**: Four quarters of 20 minutes each (plus time-on for stoppages)
- **Players**: 18 players on field per team, with unlimited substitutions from a bench of 4 players

## AFL Teams (2025 Season)

The AFL consists of 18 teams competing across Australia:

### Victorian Teams:
- **Adelaide Crows** (Adelaide, SA)
- **Brisbane Lions** (Brisbane, QLD)
- **Carlton Blues** (Melbourne, VIC)
- **Collingwood Magpies** (Melbourne, VIC)
- **Essendon Bombers** (Melbourne, VIC)
- **Fremantle Dockers** (Perth, WA)
- **Geelong Cats** (Geelong, VIC)
- **Gold Coast Suns** (Gold Coast, QLD)
- **Greater Western Sydney Giants** (Sydney, NSW)
- **Hawthorn Hawks** (Melbourne, VIC)
- **Melbourne Demons** (Melbourne, VIC)
- **North Melbourne Kangaroos** (Melbourne, VIC)
- **Port Adelaide Power** (Adelaide, SA)
- **Richmond Tigers** (Melbourne, VIC)
- **St Kilda Saints** (Melbourne, VIC)
- **Sydney Swans** (Sydney, NSW)
- **West Coast Eagles** (Perth, WA)
- **Western Bulldogs** (Melbourne, VIC)

## 2025 AFL Season Fixture

The 2025 AFL season typically runs from March to September, with the following structure:

### Regular Season (Rounds 1-23):
- Each team plays 22 matches
- Teams play each other once or twice depending on the fixture
- Traditional rivalries and blockbuster matches are scheduled strategically

### Finals Series:
- **Week 1**: Qualifying Finals and Elimination Finals
- **Week 2**: Semi Finals
- **Week 3**: Preliminary Finals
- **Week 4**: Grand Final (usually last Saturday in September)

### Key Dates for 2025:
- **Season Start**: Early March 2025
- **Anzac Day**: April 25, 2025 (Collingwood vs Essendon)
- **Dreamtime at the 'G**: May/June 2025 (Richmond vs Essendon)
- **Queen's Birthday**: June 2025 (Collingwood vs Melbourne)
- **Grand Final**: Late September 2025

## Project Overview

This tool aims to predict AFL match outcomes by analyzing:
- Historical head-to-head records
- Current team form and performance metrics
- Player availability and injuries
- Home/away advantage
- Weather conditions
- Venue-specific factors
- Recent team statistics (scoring, defense, etc.)

### Data Sources

The tool uses **real AFL data** obtained through web scraping from [FinalSiren.com](https://finalsiren.com/).

The scraping approach gets real, up-to-date data including ladder positions, match results, team form, and head-to-head statistics from the current AFL season.

## Getting Started

### Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd afl-predictor
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Run the tool:
```bash
python afl_predictor.py --help
```

### Quick Start

1. **List all teams:**
```bash
python afl_predictor.py teams
```

2. **Predict a match:**
```bash
python afl_predictor.py predict collingwood carlton --venue "MCG"
```

3. **Check team form:**
```bash
python afl_predictor.py form richmond
```

4. **View head-to-head stats:**
```bash
python afl_predictor.py h2h essendon collingwood
```

5. **Show current ladder:**
```bash
python afl_predictor.py ladder
```

6. **Get detailed team stats:**
```bash
python afl_predictor.py stats melbourne
```

### Available Commands

- `teams` - List all AFL teams
- `predict <home_team> <away_team> [--venue]` - Predict match outcome
- `form <team>` - Get current form for a team
- `h2h <team1> <team2>` - Get head-to-head statistics
- `ladder` - Show current AFL ladder
- `stats <team>` - Get detailed team statistics
- `help-teams` - Show available team keys
- `test-scraping` - Test web scraping functionality

### Using Real AFL Data

The tool automatically uses real AFL data from web scraping. To test the scraping functionality:

```bash
python afl_predictor.py test-scraping
```

## Features

- **Match Prediction**: Calculate win probabilities for upcoming matches
- **Historical Analysis**: Review past predictions and accuracy
- **Team Performance Tracking**: Monitor team form and statistics
- **Customizable Models**: Adjust prediction parameters based on different factors

## Contributing

This project is in development. Contributions and suggestions are welcome!

## License

[To be determined] 