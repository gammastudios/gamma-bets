"""
AFL Web Scraper
Scrapes real AFL data from public websites
"""

import requests
from bs4 import BeautifulSoup
import pandas as pd
import json
import time
from typing import Dict, List, Optional
from datetime import datetime, timedelta
import os
from config import DATA_SOURCES

class AFLScraper:
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })
        self.cache_dir = "cache"
        os.makedirs(self.cache_dir, exist_ok=True)
    
    def _make_request(self, url: str, cache_file: str = None) -> Optional[BeautifulSoup]:
        """Make HTTP request with caching and delays"""
        if cache_file and os.path.exists(cache_file):
            with open(cache_file, 'r', encoding='utf-8') as f:
                return BeautifulSoup(f.read(), 'html.parser')
        
        try:
            # Add delay between requests to be respectful
            time.sleep(2)
            
            # Add more realistic headers to avoid being blocked
            headers = {
                'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
                'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
                'Accept-Language': 'en-US,en;q=0.5',
                'Accept-Encoding': 'gzip, deflate',
                'Connection': 'keep-alive',
                'Upgrade-Insecure-Requests': '1',
                'Referer': 'https://www.google.com/',
            }
            
            print(f"Requesting: {url}")
            response = self.session.get(url, headers=headers, timeout=15)
            response.raise_for_status()
            soup = BeautifulSoup(response.content, 'html.parser')
            
            if cache_file:
                with open(cache_file, 'w', encoding='utf-8') as f:
                    f.write(str(soup))
            
            return soup
        except Exception as e:
            print(f"Error scraping {url}: {e}")
            return None
    
    def scrape_afl_ladder(self) -> List[Dict]:
        """Scrape current AFL ladder from afl.com.au"""
        urls = [
            "https://www.afl.com.au/stats",
            "https://www.afl.com.au/stats/ladder",
            "https://www.afl.com.au/ladder"
        ]
        
        for url in urls:
            cache_file = os.path.join(self.cache_dir, f"ladder_{url.split('/')[-1]}.html")
            soup = self._make_request(url, cache_file)
            
            if soup:
                ladder_data = []
                
                try:
                    # Look for ladder table with various selectors
                    ladder_table = (
                        soup.find('table', {'class': 'ladder-table'}) or
                        soup.find('table', {'class': 'table'}) or
                        soup.find('div', {'class': 'ladder'}) or
                        soup.find('table', {'class': 'standings-table'}) or
                        soup.find('table', {'class': 'stats-table'})
                    )
                    
                    if ladder_table:
                        rows = ladder_table.find_all('tr')[1:]  # Skip header
                        
                        for row in rows:
                            cells = row.find_all(['td', 'th'])
                            if len(cells) >= 8:
                                try:
                                    team_data = {
                                        'position': int(cells[0].get_text(strip=True)),
                                        'team': cells[1].get_text(strip=True),
                                        'played': int(cells[2].get_text(strip=True)),
                                        'wins': int(cells[3].get_text(strip=True)),
                                        'losses': int(cells[4].get_text(strip=True)),
                                        'draws': int(cells[5].get_text(strip=True)),
                                        'points': int(cells[6].get_text(strip=True)),
                                        'percentage': float(cells[7].get_text(strip=True).replace('%', ''))
                                    }
                                    ladder_data.append(team_data)
                                except (ValueError, IndexError) as e:
                                    print(f"Error parsing row: {e}")
                                    continue
                    
                    # If table not found, try alternative selectors
                    if not ladder_data:
                        # Look for ladder data in JSON format
                        scripts = soup.find_all('script', {'type': 'application/json'})
                        for script in scripts:
                            try:
                                data = json.loads(script.string)
                                if 'ladder' in str(data).lower():
                                    # Extract ladder data from JSON
                                    pass
                            except:
                                continue
                    
                    if ladder_data:
                        print(f"✅ Found ladder data from {url}")
                        return ladder_data
                
                except Exception as e:
                    print(f"Error parsing ladder from {url}: {e}")
                    continue
        
        return []
    
    def scrape_match_results(self, season: int = 2024) -> List[Dict]:
        """Scrape match results from afl.com.au"""
        urls = [
            f"https://www.afl.com.au/stats",
            f"https://www.afl.com.au/results",
            f"https://www.afl.com.au/fixture"
        ]
        
        for url in urls:
            cache_file = os.path.join(self.cache_dir, f"results_{season}_{url.split('/')[-1]}.html")
            soup = self._make_request(url, cache_file)
            
            if soup:
                matches_data = []
                
                try:
                    # Look for match results with various selectors
                    match_containers = (
                        soup.find_all('div', {'class': 'match-result'}) or
                        soup.find_all('div', {'class': 'game'}) or
                        soup.find_all('tr', {'class': 'match'}) or
                        soup.find_all('div', {'class': 'result'}) or
                        soup.find_all('div', {'class': 'fixture-item'})
                    )
                    
                    for container in match_containers:
                        try:
                            # Extract match data with flexible selectors
                            home_team = (
                                container.find('span', {'class': 'home-team'}) or
                                container.find('div', {'class': 'home-team'}) or
                                container.find('td', {'class': 'home-team'})
                            )
                            away_team = (
                                container.find('span', {'class': 'away-team'}) or
                                container.find('div', {'class': 'away-team'}) or
                                container.find('td', {'class': 'away-team'})
                            )
                            home_score = (
                                container.find('span', {'class': 'home-score'}) or
                                container.find('div', {'class': 'home-score'}) or
                                container.find('td', {'class': 'home-score'})
                            )
                            away_score = (
                                container.find('span', {'class': 'away-score'}) or
                                container.find('div', {'class': 'away-score'}) or
                                container.find('td', {'class': 'away-score'})
                            )
                            date_elem = (
                                container.find('span', {'class': 'date'}) or
                                container.find('div', {'class': 'date'}) or
                                container.find('td', {'class': 'date'})
                            )
                            
                            if home_team and away_team and home_score and away_score:
                                try:
                                    match_data = {
                                        'home_team': home_team.get_text(strip=True),
                                        'away_team': away_team.get_text(strip=True),
                                        'home_score': int(home_score.get_text(strip=True)),
                                        'away_score': int(away_score.get_text(strip=True)),
                                        'date': date_elem.get_text(strip=True) if date_elem else datetime.now().strftime('%Y-%m-%d'),
                                        'winner': home_team.get_text(strip=True) if int(home_score.get_text(strip=True)) > int(away_score.get_text(strip=True)) else away_team.get_text(strip=True)
                                    }
                                    matches_data.append(match_data)
                                except (ValueError, AttributeError) as e:
                                    print(f"Error parsing match scores: {e}")
                                    continue
                        
                        except Exception as e:
                            print(f"Error parsing match: {e}")
                            continue
                    
                    if matches_data:
                        print(f"✅ Found {len(matches_data)} match results from {url}")
                        return matches_data
                
                except Exception as e:
                    print(f"Error parsing results from {url}: {e}")
                    continue
        
        return []
    
    def scrape_match_results_from_finalsiren(self, season: int = 2024) -> List[Dict]:
        """Scrape match results from finalsiren.com"""
        url = f"https://finalsiren.com/Results.asp?SeasonID={season}"
        cache_file = os.path.join(self.cache_dir, f"finalsiren_results_{season}.html")
        
        soup = self._make_request(url, cache_file)
        if not soup:
            return []
        
        matches_data = []
        
        try:
            # Look for match results tables
            tables = soup.find_all('table')
            
            for table in tables:
                rows = table.find_all('tr')
                if len(rows) < 3:  # Need at least header and two team rows
                    continue
                
                # Check if this looks like a match result table
                # FinalSiren format: Team1 | Q1 | Q2 | Q3 | Q4 | Total | Team2 | Q1 | Q2 | Q3 | Q4 | Total
                for i in range(0, len(rows) - 1, 2):
                    if i + 1 >= len(rows):
                        break
                    
                    try:
                        team1_row = rows[i]
                        team2_row = rows[i + 1]
                        
                        team1_cells = team1_row.find_all(['td', 'th'])
                        team2_cells = team2_row.find_all(['td', 'th'])
                        
                        if len(team1_cells) >= 6 and len(team2_cells) >= 6:
                            # Extract team names
                            team1_name = team1_cells[0].get_text(strip=True)
                            team2_name = team2_cells[0].get_text(strip=True)
                            
                            # Extract scores (last number in each row is total)
                            team1_total = int(team1_cells[-1].get_text(strip=True))
                            team2_total = int(team2_cells[-1].get_text(strip=True))
                            
                            # Extract venue and date from the row after the match
                            venue_date = ""
                            if i + 2 < len(rows):
                                venue_cell = rows[i + 2].find(['td', 'th'])
                                if venue_cell:
                                    venue_date = venue_cell.get_text(strip=True)
                            
                            # Determine winner
                            winner = team1_name if team1_total > team2_total else team2_name
                            
                            match_data = {
                                'home_team': team1_name,
                                'away_team': team2_name,
                                'home_score': team1_total,
                                'away_score': team2_total,
                                'date': venue_date,  # Will contain date info
                                'venue': venue_date,  # Will contain venue info
                                'winner': winner
                            }
                            matches_data.append(match_data)
                    
                    except (ValueError, IndexError) as e:
                        print(f"Error parsing finalsiren match: {e}")
                        continue
        
        except Exception as e:
            print(f"Error parsing finalsiren results: {e}")
        
        if matches_data:
            print(f"✅ Found {len(matches_data)} match results from finalsiren.com")
        
        return matches_data
    
    def _extract_score(self, score_text: str) -> int:
        """Extract total score from AFL score format (e.g., '12.12.84' -> 84)"""
        try:
            # Split by dots and get the last number
            parts = score_text.split('.')
            if len(parts) >= 3:
                return int(parts[-1])
            return 0
        except:
            return 0
    
    def scrape_from_alternative_sources(self) -> List[Dict]:
        """Try alternative AFL data sources"""
        alternative_urls = [
            "https://www.afl.com.au/stats/ladder",
            "https://www.afl.com.au/standings",
            "https://www.afl.com.au/ladder",
            "https://www.espn.com.au/afl/standings",
            "https://www.foxsports.com.au/afl/ladder"
        ]
        
        for url in alternative_urls:
            cache_file = os.path.join(self.cache_dir, f"alternative_{url.split('/')[-1]}.html")
            soup = self._make_request(url, cache_file)
            
            if soup:
                ladder_data = []
                
                try:
                    # Look for ladder table with various selectors
                    ladder_table = (
                        soup.find('table', {'class': 'ladder-table'}) or
                        soup.find('table', {'class': 'table'}) or
                        soup.find('div', {'class': 'ladder'}) or
                        soup.find('table', {'class': 'standings-table'}) or
                        soup.find('table', {'class': 'stats-table'}) or
                        soup.find('table', {'class': 'standings'})
                    )
                    
                    if ladder_table:
                        rows = ladder_table.find_all('tr')[1:]  # Skip header
                        
                        for row in rows:
                            cells = row.find_all(['td', 'th'])
                            if len(cells) >= 8:
                                try:
                                    team_data = {
                                        'position': int(cells[0].get_text(strip=True)),
                                        'team': cells[1].get_text(strip=True),
                                        'played': int(cells[2].get_text(strip=True)),
                                        'wins': int(cells[3].get_text(strip=True)),
                                        'losses': int(cells[4].get_text(strip=True)),
                                        'draws': int(cells[5].get_text(strip=True)),
                                        'points': int(cells[6].get_text(strip=True)),
                                        'percentage': float(cells[7].get_text(strip=True).replace('%', ''))
                                    }
                                    ladder_data.append(team_data)
                                except (ValueError, IndexError) as e:
                                    print(f"Error parsing row from {url}: {e}")
                                    continue
                    
                    if ladder_data:
                        print(f"✅ Found ladder data from {url}")
                        return ladder_data
                
                except Exception as e:
                    print(f"Error parsing {url}: {e}")
                    continue
        
        return []
    
    def scrape_team_stats(self, team_name: str) -> Dict:
        """Scrape individual team statistics"""
        # Try different team stat pages
        urls = [
            f"https://www.afl.com.au/teams/{team_name.lower().replace(' ', '-')}/stats",
            f"https://www.afl.com.au/teams/{team_name.lower().replace(' ', '-')}",
            f"https://www.afl.com.au/stats/teams/{team_name.lower().replace(' ', '-')}"
        ]
        
        for url in urls:
            cache_file = os.path.join(self.cache_dir, f"team_{team_name.lower().replace(' ', '_')}.html")
            soup = self._make_request(url, cache_file)
            
            if soup:
                try:
                    # Extract team statistics
                    stats = {}
                    
                    # Look for various stat elements
                    stat_elements = soup.find_all(['div', 'span'], {'class': ['stat', 'statistic', 'metric']})
                    
                    for elem in stat_elements:
                        label = elem.find('span', {'class': 'label'})
                        value = elem.find('span', {'class': 'value'})
                        
                        if label and value:
                            stats[label.get_text(strip=True)] = value.get_text(strip=True)
                    
                    if stats:
                        return stats
                
                except Exception as e:
                    print(f"Error parsing team stats for {team_name}: {e}")
                    continue
        
        return {}
    
    def scrape_fixtures(self, season: int = 2024) -> List[Dict]:
        """Scrape upcoming fixtures"""
        url = f"https://www.afl.com.au/fixture"
        cache_file = os.path.join(self.cache_dir, f"fixtures_{season}.html")
        
        soup = self._make_request(url, cache_file)
        if not soup:
            return []
        
        fixtures_data = []
        
        try:
            # Look for fixture data
            fixture_containers = soup.find_all('div', {'class': 'fixture'}) or \
                                soup.find_all('div', {'class': 'game'}) or \
                                soup.find_all('tr', {'class': 'fixture'})
            
            for container in fixture_containers:
                try:
                    # Extract fixture data
                    home_team = container.find('span', {'class': 'home-team'})
                    away_team = container.find('span', {'class': 'away-team'})
                    date_elem = container.find('span', {'class': 'date'})
                    venue_elem = container.find('span', {'class': 'venue'})
                    
                    if home_team and away_team:
                        fixture_data = {
                            'home_team': home_team.get_text(strip=True),
                            'away_team': away_team.get_text(strip=True),
                            'date': date_elem.get_text(strip=True) if date_elem else '',
                            'venue': venue_elem.get_text(strip=True) if venue_elem else '',
                            'round': container.find('span', {'class': 'round'}).get_text(strip=True) if container.find('span', {'class': 'round'}) else ''
                        }
                        fixtures_data.append(fixture_data)
                
                except Exception as e:
                    print(f"Error parsing fixture: {e}")
                    continue
        
        except Exception as e:
            print(f"Error parsing fixtures: {e}")
        
        return fixtures_data
    
    def scrape_from_finalsiren(self) -> List[Dict]:
        """Scrape data from finalsiren.com"""
        url = "https://finalsiren.com/"
        cache_file = os.path.join(self.cache_dir, "finalsiren_ladder.html")
        
        soup = self._make_request(url, cache_file)
        if not soup:
            return []
        
        ladder_data = []
        
        try:
            # Look for ladder table on the homepage
            tables = soup.find_all('table')
            
            for table in tables:
                rows = table.find_all('tr')
                if len(rows) < 2:  # Need at least header and one data row
                    continue
                
                # Check if this looks like a ladder table
                header_cells = rows[0].find_all(['th', 'td'])
                if len(header_cells) >= 6:
                    # Try to parse as ladder data
                    for row in rows[1:]:  # Skip header
                        cells = row.find_all(['td', 'th'])
                        if len(cells) >= 6:
                            try:
                                # Look for position, team name, and stats
                                position_text = cells[0].get_text(strip=True)
                                team_text = cells[1].get_text(strip=True)
                                
                                # Check if this looks like ladder data
                                if position_text.isdigit() and team_text:
                                    position = int(position_text)
                                    
                                    # Try to extract other stats
                                    played = int(cells[2].get_text(strip=True)) if len(cells) > 2 else 0
                                    wins = int(cells[3].get_text(strip=True)) if len(cells) > 3 else 0
                                    losses = int(cells[4].get_text(strip=True)) if len(cells) > 4 else 0
                                    draws = int(cells[5].get_text(strip=True)) if len(cells) > 5 else 0
                                    points = int(cells[6].get_text(strip=True)) if len(cells) > 6 else 0
                                    percentage = float(cells[7].get_text(strip=True).replace('%', '')) if len(cells) > 7 else 0
                                    
                                    team_data = {
                                        'position': position,
                                        'team': team_text,
                                        'played': played,
                                        'wins': wins,
                                        'losses': losses,
                                        'draws': draws,
                                        'points': points,
                                        'percentage': percentage
                                    }
                                    ladder_data.append(team_data)
                            except (ValueError, IndexError) as e:
                                print(f"Error parsing finalsiren row: {e}")
                                continue
                
                if ladder_data:
                    break  # Found ladder data, stop looking
        
        except Exception as e:
            print(f"Error parsing finalsiren: {e}")
        
        if ladder_data:
            print(f"✅ Found ladder data from finalsiren.com")
        
        return ladder_data

class AFLDataScraper:
    """Main scraper class that combines multiple sources"""
    
    def __init__(self):
        self.scraper = AFLScraper()
    
    def get_ladder_data(self) -> List[Dict]:
        """Get ladder data from multiple sources"""
        print("Scraping AFL ladder data...")
        
        # Try FinalSiren first (most reliable)
        print("Trying finalsiren.com...")
        ladder_data = self.scraper.scrape_from_finalsiren()
        
        # If no data, try AFL.com.au
        if not ladder_data:
            print("Trying AFL.com.au...")
            ladder_data = self.scraper.scrape_afl_ladder()
        
        # If still no data, try alternative sources
        if not ladder_data:
            print("Trying alternative sources...")
            ladder_data = self.scraper.scrape_from_alternative_sources()
        
        if ladder_data:
            print(f"✅ Scraped ladder data for {len(ladder_data)} teams")
        else:
            print("❌ Could not scrape ladder data")
        
        return ladder_data
    
    def get_match_results(self, season: int = 2024) -> List[Dict]:
        """Get match results from scraping"""
        print(f"Scraping match results for {season}...")
        
        # Try FinalSiren first (most reliable)
        print("Trying finalsiren.com...")
        matches_data = self.scraper.scrape_match_results_from_finalsiren(season)
        
        # If no data, try AFL.com.au
        if not matches_data:
            print("Trying AFL.com.au...")
            matches_data = self.scraper.scrape_match_results(season)
        
        if matches_data:
            print(f"✅ Scraped {len(matches_data)} match results")
        else:
            print("❌ Could not scrape match results")
        
        return matches_data
    
    def get_fixtures(self, season: int = 2024) -> List[Dict]:
        """Get upcoming fixtures"""
        print(f"Scraping fixtures for {season}...")
        
        fixtures_data = self.scraper.scrape_fixtures(season)
        
        if fixtures_data:
            print(f"✅ Scraped {len(fixtures_data)} fixtures")
        else:
            print("❌ Could not scrape fixtures")
        
        return fixtures_data

def test_scraping():
    """Test the scraping functionality"""
    scraper = AFLDataScraper()
    
    print("Testing AFL data scraping...")
    
    # Test ladder scraping
    ladder = scraper.get_ladder_data()
    if ladder:
        print(f"✅ Ladder scraping works - found {len(ladder)} teams")
        for team in ladder[:3]:  # Show first 3 teams
            print(f"  {team['position']}. {team['team']} - {team['wins']}W-{team['losses']}L")
        ladder_success = True
    else:
        print("❌ Ladder scraping failed")
        ladder_success = False
    
    # Test match results scraping
    matches = scraper.get_match_results()
    if matches:
        print(f"✅ Match results scraping works - found {len(matches)} matches")
        matches_success = True
    else:
        print("❌ Match results scraping failed")
        matches_success = False
    
    return ladder_success or matches_success

if __name__ == "__main__":
    test_scraping() 