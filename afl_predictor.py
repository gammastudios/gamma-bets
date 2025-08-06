#!/usr/bin/env python3
"""
AFL Win Probability Predictor - Command Line Tool
"""

import click
import pandas as pd
import numpy as np
from typing import Dict, List, Tuple
import json
from datetime import datetime, date
from tabulate import tabulate
from data_manager import AFLDataManager
from teams_data import AFL_TEAMS

class AFLPredictor:
    def __init__(self):
        self.teams = AFL_TEAMS
        self.data_manager = AFLDataManager()
    
    def load_data(self):
        """Load historical data and current form"""
        # Data is now loaded by the data manager
        pass
    
    def get_team_info(self, team_key: str) -> Dict:
        """Get team information by key"""
        return self.teams.get(team_key.lower(), {})
    
    def list_teams(self) -> List[Dict]:
        """List all AFL teams"""
        return [
            {"key": key, "name": info["name"], "state": info["state"], "city": info["city"]}
            for key, info in self.teams.items()
        ]
    
    def predict_match(self, home_team: str, away_team: str, venue: str = None) -> Dict:
        """Predict match outcome between two teams"""
        home_info = self.get_team_info(home_team)
        away_info = self.get_team_info(away_team)
        
        if not home_info or not away_info:
            return {"error": "Invalid team names provided"}
        
        # Use data manager for prediction
        prediction_result = self.data_manager.predict_match_outcome(home_team, away_team, venue)
        
        if not prediction_result:
            return {"error": "Unable to generate prediction"}
        
        return {
            "home_team": home_info["name"],
            "away_team": away_info["name"],
            "venue": venue or "TBD",
            "home_win_probability": prediction_result["home_win_probability"],
            "away_win_probability": prediction_result["away_win_probability"],
            "prediction": self.get_team_info(prediction_result["prediction"])["name"],
            "confidence": prediction_result["confidence"],
            "factors": prediction_result.get("factors", {})
        }
    
    def get_team_form(self, team: str) -> Dict:
        """Get current form for a team"""
        team_info = self.get_team_info(team)
        if not team_info:
            return {"error": "Invalid team name"}
        
        # Get form data from data manager
        form_data = self.data_manager.form_data.get(team, {})
        stats_data = self.data_manager.team_stats.get(team, {})
        
        if not form_data:
            return {"error": "No form data available"}
        
        return {
            "team": team_info["name"],
            "recent_form": form_data.get("recent_form", []),
            "last_5_games": form_data.get("last_5_games", "0W-0L"),
            "current_position": len([s for s in self.data_manager.team_stats.values() if s.get("win_percentage", 0) > stats_data.get("win_percentage", 0)]) + 1,
            "points": int(stats_data.get("wins", 0) * 4),
            "form_percentage": form_data.get("form_percentage", 0),
            "current_streak": form_data.get("current_streak", 0),
            "total_matches": stats_data.get("total_matches", 0),
            "win_percentage": stats_data.get("win_percentage", 0)
        }
    
    def get_head_to_head(self, team1: str, team2: str) -> Dict:
        """Get head-to-head statistics between two teams"""
        team1_info = self.get_team_info(team1)
        team2_info = self.get_team_info(team2)
        
        if not team1_info or not team2_info:
            return {"error": "Invalid team names provided"}
        
        # Get head-to-head data from data manager
        h2h_data = self.data_manager.get_head_to_head_stats(team1, team2)
        
        if not h2h_data:
            return {"error": "No head-to-head data available"}
        
        return {
            "team1": team1_info["name"],
            "team2": team2_info["name"],
            "total_matches": h2h_data.get("total_matches", 0),
            "team1_wins": h2h_data.get("team1_wins", 0),
            "team2_wins": h2h_data.get("team2_wins", 0),
            "draws": 0,  # AFL doesn't have draws in regular season
            "last_5_results": h2h_data.get("last_5_results", []),
            "team1_win_percentage": h2h_data.get("team1_win_percentage", 0)
        }

@click.group()
def cli():
    """AFL Win Probability Predictor - Command Line Tool"""
    pass

@cli.command()
def teams():
    """List all AFL teams"""
    predictor = AFLPredictor()
    teams_data = predictor.list_teams()
    
    headers = ["Key", "Team Name", "State", "City"]
    table_data = [[team["key"], team["name"], team["state"], team["city"]] for team in teams_data]
    
    click.echo("AFL Teams:")
    click.echo(tabulate(table_data, headers=headers, tablefmt="grid"))

@cli.command()
@click.argument('home_team')
@click.argument('away_team')
@click.option('--venue', '-v', help='Match venue')
def predict(home_team, away_team, venue):
    """Predict match outcome between two teams"""
    predictor = AFLPredictor()
    result = predictor.predict_match(home_team, away_team, venue)
    
    if "error" in result:
        click.echo(f"Error: {result['error']}")
        return
    
    click.echo(f"\nMatch Prediction:")
    click.echo(f"Home Team: {result['home_team']}")
    click.echo(f"Away Team: {result['away_team']}")
    click.echo(f"Venue: {result['venue']}")
    click.echo(f"Home Win Probability: {result['home_win_probability']:.1%}")
    click.echo(f"Away Win Probability: {result['away_win_probability']:.1%}")
    click.echo(f"Predicted Winner: {result['prediction']}")
    click.echo(f"Confidence: {result['confidence']:.1%}")

@cli.command()
@click.argument('team')
def form(team):
    """Get current form for a team"""
    predictor = AFLPredictor()
    result = predictor.get_team_form(team)
    
    if "error" in result:
        click.echo(f"Error: {result['error']}")
        return
    
    click.echo(f"\nTeam Form - {result['team']}:")
    click.echo(f"Recent Form: {' '.join(result['recent_form'])}")
    click.echo(f"Last 5 Games: {result['last_5_games']}")
    click.echo(f"Current Position: {result['current_position']}")
    click.echo(f"Points: {result['points']}")

@cli.command()
@click.argument('team1')
@click.argument('team2')
def h2h(team1, team2):
    """Get head-to-head statistics between two teams"""
    predictor = AFLPredictor()
    result = predictor.get_head_to_head(team1, team2)
    
    if "error" in result:
        click.echo(f"Error: {result['error']}")
        return
    
    click.echo(f"\nHead-to-Head: {result['team1']} vs {result['team2']}")
    click.echo(f"Total Matches: {result['total_matches']}")
    click.echo(f"{result['team1']} Wins: {result['team1_wins']}")
    click.echo(f"{result['team2']} Wins: {result['team2_wins']}")
    click.echo(f"Draws: {result['draws']}")
    click.echo(f"Last 5 Results: {' '.join(result['last_5_results'])}")

@cli.command()
def help_teams():
    """Show help for team names"""
    predictor = AFLPredictor()
    teams_data = predictor.list_teams()
    
    click.echo("Available team keys (use these in commands):")
    for team in teams_data:
        click.echo(f"  {team['key']:<20} - {team['name']}")

@cli.command()
def test_scraping():
    """Test web scraping functionality"""
    from afl_scraper import test_scraping
    
    click.echo("Testing AFL web scraping...")
    
    success = test_scraping()
    
    if success:
        click.echo("✅ Web scraping successful!")
        click.echo("Real AFL data is now available")
    else:
        click.echo("❌ Web scraping failed")
        click.echo("Check your internet connection")
    
    return success

@cli.command()
def ladder():
    """Show current AFL ladder based on historical data"""
    predictor = AFLPredictor()
    
    # Get all team stats and sort by win percentage
    team_stats = []
    for team_key, team_info in AFL_TEAMS.items():
        stats = predictor.data_manager.team_stats.get(team_key, {})
        if stats:
            team_stats.append({
                'position': 0,  # Will be calculated
                'team': team_info['name'],
                'played': stats.get('total_matches', 0),
                'wins': stats.get('wins', 0),
                'losses': stats.get('losses', 0),
                'win_percentage': stats.get('win_percentage', 0),
                'points': stats.get('wins', 0) * 4,
                'avg_for': stats.get('avg_score_for', 0),
                'avg_against': stats.get('avg_score_against', 0)
            })
    
    # Sort by win percentage and assign positions
    team_stats.sort(key=lambda x: x['win_percentage'], reverse=True)
    for i, team in enumerate(team_stats):
        team['position'] = i + 1
    
    headers = ["Pos", "Team", "P", "W", "L", "Win%", "Pts", "Avg For", "Avg Against"]
    table_data = [
        [team['position'], team['team'], team['played'], team['wins'], 
         team['losses'], f"{team['win_percentage']:.1%}", team['points'],
         f"{team['avg_for']:.1f}", f"{team['avg_against']:.1f}"]
        for team in team_stats
    ]
    
    click.echo("AFL Ladder (Based on Historical Data):")
    click.echo(tabulate(table_data, headers=headers, tablefmt="grid"))

@cli.command()
@click.argument('team')
def stats(team):
    """Get detailed statistics for a team"""
    predictor = AFLPredictor()
    team_info = predictor.get_team_info(team)
    
    if not team_info:
        click.echo(f"Error: Invalid team '{team}'")
        return
    
    stats_data = predictor.data_manager.team_stats.get(team, {})
    form_data = predictor.data_manager.form_data.get(team, {})
    
    if not stats_data:
        click.echo(f"Error: No data available for {team_info['name']}")
        return
    
    click.echo(f"\nDetailed Statistics - {team_info['name']}:")
    click.echo(f"Total Matches: {stats_data.get('total_matches', 0)}")
    click.echo(f"Wins: {stats_data.get('wins', 0)}")
    click.echo(f"Losses: {stats_data.get('losses', 0)}")
    click.echo(f"Win Percentage: {stats_data.get('win_percentage', 0):.1%}")
    click.echo(f"Average Score For: {stats_data.get('avg_score_for', 0):.1f}")
    click.echo(f"Average Score Against: {stats_data.get('avg_score_against', 0):.1f}")
    click.echo(f"Recent Form: {' '.join(form_data.get('recent_form', []))}")
    click.echo(f"Form Percentage: {form_data.get('form_percentage', 0):.1%}")
    click.echo(f"Current Streak: {form_data.get('current_streak', 0)}")

if __name__ == '__main__':
    cli() 