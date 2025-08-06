#!/usr/bin/env python3
"""
Test script for AFL Predictor
"""

import subprocess
import sys
from afl_predictor import AFLPredictor

def test_basic_functionality():
    """Test basic functionality of the AFL predictor"""
    print("Testing AFL Predictor...")
    
    # Initialize predictor
    predictor = AFLPredictor()
    
    # Test 1: List teams
    print("\n1. Testing team listing...")
    teams = predictor.list_teams()
    assert len(teams) == 18, f"Expected 18 teams, got {len(teams)}"
    print("✓ Team listing works")
    
    # Test 2: Get team info
    print("\n2. Testing team info...")
    team_info = predictor.get_team_info("collingwood")
    assert team_info["name"] == "Collingwood Magpies", f"Expected Collingwood Magpies, got {team_info['name']}"
    print("✓ Team info works")
    
    # Test 3: Predict match
    print("\n3. Testing match prediction...")
    prediction = predictor.predict_match("collingwood", "carlton")
    assert "home_win_probability" in prediction, "Prediction should contain home_win_probability"
    assert "away_win_probability" in prediction, "Prediction should contain away_win_probability"
    print("✓ Match prediction works")
    
    # Test 4: Get team form
    print("\n4. Testing team form...")
    form = predictor.get_team_form("richmond")
    assert "recent_form" in form, "Form should contain recent_form"
    print("✓ Team form works")
    
    # Test 5: Get head-to-head
    print("\n5. Testing head-to-head...")
    h2h = predictor.get_head_to_head("essendon", "collingwood")
    assert "total_matches" in h2h, "H2H should contain total_matches"
    print("✓ Head-to-head works")
    
    print("\n🎉 All tests passed!")

def test_command_line():
    """Test command line interface"""
    print("\nTesting command line interface...")
    
    # Test help
    result = subprocess.run([sys.executable, "afl_predictor.py", "--help"], 
                          capture_output=True, text=True)
    assert result.returncode == 0, "Help command should succeed"
    print("✓ Help command works")
    
    # Test teams command
    result = subprocess.run([sys.executable, "afl_predictor.py", "teams"], 
                          capture_output=True, text=True)
    assert result.returncode == 0, "Teams command should succeed"
    assert "Adelaide Crows" in result.stdout, "Teams output should contain team names"
    print("✓ Teams command works")
    
    # Test predict command
    result = subprocess.run([sys.executable, "afl_predictor.py", "predict", "collingwood", "carlton"], 
                          capture_output=True, text=True)
    assert result.returncode == 0, "Predict command should succeed"
    assert "Match Prediction:" in result.stdout, "Predict output should contain prediction"
    print("✓ Predict command works")
    
    print("🎉 All command line tests passed!")

def test_data_generation():
    """Test data generation"""
    print("\nTesting data generation...")
    
    from data_manager import AFLDataManager
    
    # Initialize data manager
    data_manager = AFLDataManager()
    
    # Check if data was generated
    assert data_manager.matches_data is not None, "Matches data should be generated"
    assert len(data_manager.team_stats) > 0, "Team stats should be calculated"
    assert len(data_manager.form_data) > 0, "Form data should be calculated"
    
    print("✓ Data generation works")
    print("🎉 All data tests passed!")

if __name__ == "__main__":
    try:
        test_basic_functionality()
        test_command_line()
        test_data_generation()
        print("\n🎉 All tests completed successfully!")
    except Exception as e:
        print(f"\n❌ Test failed: {e}")
        sys.exit(1) 