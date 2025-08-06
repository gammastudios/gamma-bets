"""
Data Manager for AFL Predictor
Handles historical data, team statistics, and form calculations
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Optional
import json
from datetime import datetime, timedelta
import os
from afl_scraper import AFLDataScraper

class AFLDataManager:
    def __init__(self, data_dir: str = "data"):
        self.data_dir = data_dir
        self.matches_data = None
        self.team_stats = {}
        self.form_data = {}
        self.scraper = AFLDataScraper()
        self.load_data()
    
    def load_data(self):
        """Load all historical data"""
        # Create data directory if it doesn't exist
        os.makedirs(self.data_dir, exist_ok=True)
        
        # Load real AFL data from scraping
        self.load_scraped_data()
    
    def load_matches_data(self):
        """Load historical matches data from scraping"""
        matches_data = self.scraper.get_match_results(season=2024)
        if matches_data:
            self.matches_data = pd.DataFrame(matches_data)
        else:
            raise Exception("No matches data available from scraping")
    
    def load_team_stats(self):
        """Load and calculate team statistics from scraping"""
        ladder_data = self.scraper.get_ladder_data()
        if ladder_data:
            for team_data in ladder_data:
                team_key = self._get_team_key(team_data['team'])
                if team_key:
                    self.team_stats[team_key] = {
                        'position': team_data['position'],
                        'played': team_data['played'],
                        'wins': team_data['wins'],
                        'losses': team_data['losses'],
                        'draws': team_data.get('draws', 0),
                        'points': team_data['points'],
                        'percentage': team_data['percentage'],
                        'win_percentage': team_data['wins'] / team_data['played'] if team_data['played'] > 0 else 0
                    }
        else:
            raise Exception("No team stats available from scraping")
    
    def calculate_team_stats(self, team: str) -> Dict:
        """Calculate comprehensive statistics for a team"""
        if self.matches_data is None:
            return {}
        
        # Get all matches involving this team
        team_matches = self.matches_data[
            (self.matches_data['home_team'] == team) | 
            (self.matches_data['away_team'] == team)
        ].copy()
        
        if team_matches.empty:
            return {}
        
        # Calculate basic stats
        total_matches = len(team_matches)
        wins = len(team_matches[team_matches['winner'] == team])
        losses = total_matches - wins
        
        # Calculate scoring stats
        home_matches = team_matches[team_matches['home_team'] == team]
        away_matches = team_matches[team_matches['away_team'] == team]
        
        avg_score_for = (
            home_matches['home_score'].sum() + away_matches['away_score'].sum()
        ) / total_matches
        
        avg_score_against = (
            home_matches['away_score'].sum() + away_matches['home_score'].sum()
        ) / total_matches
        
        # Recent form (last 10 matches)
        recent_matches = team_matches.sort_values('date').tail(10)
        recent_wins = len(recent_matches[recent_matches['winner'] == team])
        recent_form = recent_wins / len(recent_matches) if len(recent_matches) > 0 else 0.5
        
        return {
            'total_matches': total_matches,
            'wins': wins,
            'losses': losses,
            'win_percentage': wins / total_matches if total_matches > 0 else 0,
            'avg_score_for': round(avg_score_for, 1),
            'avg_score_against': round(avg_score_against, 1),
            'recent_form': round(recent_form, 3),
            'last_10_matches': len(recent_matches),
            'last_10_wins': recent_wins
        }
    
    def calculate_form(self):
        """Calculate current form for all teams using real data"""
        if self.matches_data is None:
            return
        
        for team in AFL_TEAMS.keys():
            self.form_data[team] = self.calculate_team_form(team)
    
    def calculate_team_form(self, team: str) -> Dict:
        """Calculate current form for a specific team"""
        if self.matches_data is None:
            return {}
        
        # Get last 5 matches
        team_matches = self.matches_data[
            (self.matches_data['home_team'] == team) | 
            (self.matches_data['away_team'] == team)
        ].sort_values('date').tail(5)
        
        if team_matches.empty:
            return {}
        
        form_results = []
        for _, match in team_matches.iterrows():
            if match['winner'] == team:
                form_results.append('W')
            else:
                form_results.append('L')
        
        wins = form_results.count('W')
        losses = form_results.count('L')
        
        return {
            'recent_form': form_results,
            'last_5_games': f"{wins}W-{losses}L",
            'form_percentage': wins / len(form_results) if len(form_results) > 0 else 0.5,
            'current_streak': self.calculate_streak(form_results)
        }
    
    def calculate_streak(self, form_results: List[str]) -> int:
        """Calculate current win/loss streak"""
        if not form_results:
            return 0
        
        streak = 0
        current_result = form_results[-1]
        
        for result in reversed(form_results):
            if result == current_result:
                streak += 1
            else:
                break
        
        return streak if current_result == 'W' else -streak
    
    def get_head_to_head_stats(self, team1: str, team2: str) -> Dict:
        """Get head-to-head statistics between two teams using real data"""
        if self.matches_data is None:
            return {}
        
        h2h_matches = self.matches_data[
            ((self.matches_data['home_team'] == team1) & (self.matches_data['away_team'] == team2)) |
            ((self.matches_data['home_team'] == team2) & (self.matches_data['away_team'] == team1))
        ].sort_values('date')
        
        if h2h_matches.empty:
            return {}
        
        total_matches = len(h2h_matches)
        team1_wins = len(h2h_matches[h2h_matches['winner'] == team1])
        team2_wins = total_matches - team1_wins
        
        # Last 5 results
        last_5 = h2h_matches.tail(5)
        last_5_results = []
        for _, match in last_5.iterrows():
            if match['winner'] == team1:
                last_5_results.append('W')
            else:
                last_5_results.append('L')
        
        return {
            'total_matches': total_matches,
            'team1_wins': team1_wins,
            'team2_wins': team2_wins,
            'team1_win_percentage': team1_wins / total_matches if total_matches > 0 else 0,
            'last_5_results': last_5_results,
            'last_5_wins': last_5_results.count('W')
        }
    
    def load_scraped_data(self):
        """Load real AFL data from web scraping"""
        print("Loading real AFL data from web scraping...")
        
        # Get ladder data
        ladder_data = self.scraper.get_ladder_data()
        if not ladder_data:
            raise Exception("Failed to load ladder data from scraping")
        
        # Convert ladder data to our format
        for team_data in ladder_data:
            team_key = self._get_team_key(team_data['team'])
            if team_key:
                self.team_stats[team_key] = {
                    'position': team_data['position'],
                    'played': team_data['played'],
                    'wins': team_data['wins'],
                    'losses': team_data['losses'],
                    'draws': team_data.get('draws', 0),
                    'points': team_data['points'],
                    'percentage': team_data['percentage'],
                    'win_percentage': team_data['wins'] / team_data['played'] if team_data['played'] > 0 else 0
                }
        print(f"Loaded real stats for {len(ladder_data)} teams")
        
        # Get match results
        matches_data = self.scraper.get_match_results(season=2024)
        if not matches_data:
            print("Warning: No match results available from scraping")
            print("Using ladder data only for predictions")
            # Create empty matches dataframe for form calculation
            self.matches_data = pd.DataFrame(columns=['match_id', 'date', 'home_team', 'away_team', 'home_score', 'away_score', 'winner', 'margin', 'venue'])
        else:
            # Transform data to our format
            transformed_matches = []
            for i, match in enumerate(matches_data):
                home_key = self._get_team_key(match['home_team'])
                away_key = self._get_team_key(match['away_team'])
                
                if home_key and away_key:
                    transformed_match = {
                        'match_id': i + 1,
                        'date': match['date'],
                        'home_team': home_key,
                        'away_team': away_key,
                        'home_score': match['home_score'],
                        'away_score': match['away_score'],
                        'winner': home_key if match['winner'] == match['home_team'] else away_key,
                        'margin': abs(match['home_score'] - match['away_score']),
                        'venue': match.get('venue', 'TBD')
                    }
                    transformed_matches.append(transformed_match)
            
            self.matches_data = pd.DataFrame(transformed_matches)
            print(f"Loaded {len(transformed_matches)} real matches")
        
        # Calculate form from real data
        self.calculate_form()
        print("Calculated form data from real matches")
    
    def _get_team_key(self, team_name: str) -> str:
        """Convert team name to our internal key format"""
        team_mapping = {
            'Adelaide': 'adelaide',
            'Adelaide Crows': 'adelaide',
            'Brisbane': 'brisbane',
            'Brisbane Lions': 'brisbane',
            'Carlton': 'carlton',
            'Carlton Blues': 'carlton',
            'Collingwood': 'collingwood',
            'Collingwood Magpies': 'collingwood',
            'Essendon': 'essendon',
            'Essendon Bombers': 'essendon',
            'Fremantle': 'fremantle',
            'Fremantle Dockers': 'fremantle',
            'Geelong': 'geelong',
            'Geelong Cats': 'geelong',
            'Gold Coast': 'gold_coast',
            'Gold Coast Suns': 'gold_coast',
            'GWS': 'gws',
            'Greater Western Sydney': 'gws',
            'Greater Western Sydney Giants': 'gws',
            'Hawthorn': 'hawthorn',
            'Hawthorn Hawks': 'hawthorn',
            'Melbourne': 'melbourne',
            'Melbourne Demons': 'melbourne',
            'North Melbourne': 'north_melbourne',
            'North Melbourne Kangaroos': 'north_melbourne',
            'Port Adelaide': 'port_adelaide',
            'Port Adelaide Power': 'port_adelaide',
            'Richmond': 'richmond',
            'Richmond Tigers': 'richmond',
            'St Kilda': 'st_kilda',
            'St Kilda Saints': 'st_kilda',
            'Sydney': 'sydney',
            'Sydney Swans': 'sydney',
            'West Coast': 'west_coast',
            'West Coast Eagles': 'west_coast',
            'Western Bulldogs': 'western_bulldogs'
        }
        
        return team_mapping.get(team_name, team_name.lower().replace(' ', '_'))
    
    def predict_match_outcome(self, home_team: str, away_team: str, venue: str = None) -> Dict:
        """Predict match outcome using historical data and form"""
        if self.matches_data is None:
            return {}
        
        home_stats = self.team_stats.get(home_team, {})
        away_stats = self.team_stats.get(away_team, {})
        home_form = self.form_data.get(home_team, {})
        away_form = self.form_data.get(away_team, {})
        h2h_stats = self.get_head_to_head_stats(home_team, away_team)
        
        if not home_stats or not away_stats:
            return {}
        
        # Calculate prediction factors
        home_advantage = 0.1  # 10% home advantage
        form_factor = 0.2     # 20% weight for recent form
        h2h_factor = 0.15     # 15% weight for head-to-head
        overall_factor = 0.55  # 55% weight for overall performance
        
        # Base probabilities
        home_base = home_stats.get('win_percentage', 0.5)
        away_base = away_stats.get('win_percentage', 0.5)
        
        # Form adjustment
        home_form_adj = home_form.get('form_percentage', 0.5) - 0.5
        away_form_adj = away_form.get('form_percentage', 0.5) - 0.5
        
        # H2H adjustment
        h2h_adj = 0
        if h2h_stats:
            h2h_adj = (h2h_stats.get('team1_win_percentage', 0.5) - 0.5) * 0.3
        
        # Calculate final probabilities
        home_prob = (
            home_base * overall_factor +
            home_form_adj * form_factor +
            h2h_adj +
            home_advantage
        )
        
        away_prob = (
            away_base * overall_factor +
            away_form_adj * form_factor -
            h2h_adj
        )
        
        # Normalize probabilities
        total_prob = home_prob + away_prob
        home_prob = max(0.1, min(0.9, home_prob / total_prob))
        away_prob = 1 - home_prob
        
        return {
            'home_win_probability': round(home_prob, 3),
            'away_win_probability': round(away_prob, 3),
            'prediction': home_team if home_prob > away_prob else away_team,
            'confidence': round(max(home_prob, away_prob), 3),
            'factors': {
                'home_advantage': home_advantage,
                'form_difference': home_form_adj - away_form_adj,
                'h2h_advantage': h2h_adj,
                'overall_performance_diff': home_base - away_base
            }
        }

# Import AFL_TEAMS from teams_data module
from teams_data import AFL_TEAMS 