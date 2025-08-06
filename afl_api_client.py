"""
AFL API Client for Champion Data API
https://docs.api.afl.championdata.com/
"""

import requests
import json
from typing import Dict, List, Optional
from datetime import datetime, timedelta
import os
from config import DATA_SOURCES

class AFLAPIClient:
    def __init__(self, api_key: str = None):
        self.base_url = "https://api.afl.championdata.io"
        self.api_key = api_key or os.getenv('AFL_API_KEY')
        self.session = requests.Session()
        
        if self.api_key:
            self.session.headers.update({
                'Authorization': f'Bearer {self.api_key}',
                'Content-Type': 'application/json'
            })
    
    def _make_request(self, endpoint: str, params: Dict = None) -> Dict:
        """Make API request with error handling"""
        try:
            url = f"{self.base_url}{endpoint}"
            response = self.session.get(url, params=params)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"API request failed: {e}")
            return {}
    
    def get_matches(self, season: int = None, round: str = None) -> List[Dict]:
        """Get match data from AFL API"""
        params = {}
        if season:
            params['season'] = season
        if round:
            params['round'] = round
            
        # Endpoint would be something like /matches or /fixtures
        # Exact endpoint depends on API documentation
        return self._make_request('/matches', params)
    
    def get_team_stats(self, team_id: str = None, season: int = None) -> Dict:
        """Get team statistics"""
        params = {}
        if team_id:
            params['team'] = team_id
        if season:
            params['season'] = season
            
        return self._make_request('/teams/stats', params)
    
    def get_ladder(self, season: int = None, round: str = None) -> List[Dict]:
        """Get current AFL ladder"""
        params = {}
        if season:
            params['season'] = season
        if round:
            params['round'] = round
            
        return self._make_request('/ladder', params)
    
    def get_player_stats(self, player_id: str = None, team_id: str = None) -> Dict:
        """Get player statistics"""
        params = {}
        if player_id:
            params['player'] = player_id
        if team_id:
            params['team'] = team_id
            
        return self._make_request('/players/stats', params)
    
    def get_fixtures(self, season: int = None, team: str = None) -> List[Dict]:
        """Get upcoming fixtures"""
        params = {}
        if season:
            params['season'] = season
        if team:
            params['team'] = team
            
        return self._make_request('/fixtures', params)
    
    def get_match_details(self, match_id: str) -> Dict:
        """Get detailed match statistics"""
        return self._make_request(f'/matches/{match_id}')
    
    def get_team_form(self, team_id: str, matches: int = 5) -> List[Dict]:
        """Get recent form for a team"""
        params = {'matches': matches}
        return self._make_request(f'/teams/{team_id}/form', params)
    
    def get_head_to_head(self, team1_id: str, team2_id: str) -> Dict:
        """Get head-to-head statistics between two teams"""
        return self._make_request(f'/teams/{team1_id}/h2h/{team2_id}')

class AFLDataIntegrator:
    """Integrates AFL API data with our existing data manager"""
    
    def __init__(self, api_key: str = None):
        self.api_client = AFLAPIClient(api_key)
        self.cache_dir = "cache"
        os.makedirs(self.cache_dir, exist_ok=True)
    
    def get_real_matches_data(self, season: int = 2024) -> List[Dict]:
        """Get real match data from AFL API"""
        cache_file = os.path.join(self.cache_dir, f"matches_{season}.json")
        
        # Check cache first
        if os.path.exists(cache_file):
            with open(cache_file, 'r') as f:
                return json.load(f)
        
        # Get from API
        matches = self.api_client.get_matches(season=season)
        
        # Transform API data to our format
        transformed_matches = []
        for match in matches:
            transformed_match = {
                'match_id': match.get('id'),
                'date': match.get('date'),
                'home_team': match.get('homeTeam', {}).get('id'),
                'away_team': match.get('awayTeam', {}).get('id'),
                'home_score': match.get('homeScore'),
                'away_score': match.get('awayScore'),
                'winner': match.get('winner'),
                'venue': match.get('venue', {}).get('name'),
                'round': match.get('round')
            }
            transformed_matches.append(transformed_match)
        
        # Cache the data
        with open(cache_file, 'w') as f:
            json.dump(transformed_matches, f)
        
        return transformed_matches
    
    def get_real_team_stats(self, season: int = 2024) -> Dict:
        """Get real team statistics from AFL API"""
        cache_file = os.path.join(self.cache_dir, f"team_stats_{season}.json")
        
        if os.path.exists(cache_file):
            with open(cache_file, 'r') as f:
                return json.load(f)
        
        # Get ladder data which contains team stats
        ladder = self.api_client.get_ladder(season=season)
        
        team_stats = {}
        for team in ladder:
            team_id = team.get('team', {}).get('id')
            if team_id:
                team_stats[team_id] = {
                    'position': team.get('position'),
                    'played': team.get('played'),
                    'wins': team.get('wins'),
                    'losses': team.get('losses'),
                    'draws': team.get('draws', 0),
                    'points': team.get('points'),
                    'percentage': team.get('percentage'),
                    'for': team.get('for'),
                    'against': team.get('against')
                }
        
        # Cache the data
        with open(cache_file, 'w') as f:
            json.dump(team_stats, f)
        
        return team_stats
    
    def get_real_form_data(self, season: int = 2024) -> Dict:
        """Get real form data for all teams"""
        cache_file = os.path.join(self.cache_dir, f"form_data_{season}.json")
        
        if os.path.exists(cache_file):
            with open(cache_file, 'r') as f:
                return json.load(f)
        
        form_data = {}
        # Get form for each team
        # This would require individual API calls for each team
        
        # Cache the data
        with open(cache_file, 'w') as f:
            json.dump(form_data, f)
        
        return form_data

def test_api_connection():
    """Test the API connection"""
    client = AFLAPIClient()
    
    # Test basic connectivity
    try:
        # Try to get current season ladder
        ladder = client.get_ladder(season=2024)
        if ladder:
            print("✅ API connection successful!")
            print(f"Found {len(ladder)} teams in ladder")
            return True
        else:
            print("❌ API returned no data")
            return False
    except Exception as e:
        print(f"❌ API connection failed: {e}")
        return False

if __name__ == "__main__":
    # Test the API connection
    test_api_connection() 