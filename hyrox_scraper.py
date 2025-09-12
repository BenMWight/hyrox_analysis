#!/usr/bin/env python3
"""
HYROX Results Scraper
Crawls through HYROX results pages and extracts athlete data including:
- Name, City, Age Group
- All workout times (Running 1, Running 2, 1000m SkiErg, etc.)
"""

# =============================================================================
# CONFIGURATION - MODIFY THESE PARAMETERS
# =============================================================================

# Division to scrape (choose one):
# - "HPRO_HYROXOVERALL" for HYROX PRO
# - "H_HYROXOVERALL" for HYROX
DIVISION = "H_HYROXOVERALL"

# Number of pages to scrape
MAX_PAGES = 500

# Gender to scrape (M for Male, F for Female)
GENDER = "M"

# Output filename
OUTPUT_FILE = "hyrox_results.csv"

# =============================================================================
# END CONFIGURATION - DO NOT MODIFY BELOW THIS LINE
# =============================================================================

import requests
from bs4 import BeautifulSoup
import pandas as pd
import time
import re
from urllib.parse import urljoin, urlparse, parse_qs
import logging

# Set up logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class HyroxScraper:
    def __init__(self):
        self.base_url = "https://results.hyrox.com/season-8/?pidp=ranking_nav&pid=list_overall"
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })
        self.athletes_data = []
        
    def get_page(self, page_num=1, division=None):
        """Get a specific page of results"""
        params = {
            'pid': 'list_overall',
            'pidp': 'ranking_nav',
            'search[sex]': GENDER
        }
        
        # Add division parameter if specified
        if division:
            params['event'] = division
        
        # Add page parameter if not first page
        if page_num > 1:
            params['page'] = page_num
        
        try:
            response = self.session.get(self.base_url, params=params, timeout=10)
            response.raise_for_status()
            return response.text
        except requests.RequestException as e:
            logger.error(f"Error fetching page {page_num}: {e}")
            return None
    
    def parse_athlete_data(self, soup):
        """Parse athlete data from the results list"""
        athletes = []
        
        # Find all athlete list items
        athlete_items = soup.find_all('li', class_='list-group-item')
        
        if not athlete_items:
            logger.warning("No athlete list items found")
            return athletes
        
        logger.info(f"Found {len(athlete_items)} athlete items")
        
        for item in athlete_items:
            try:
                # Extract rank
                rank_elem = item.find('div', class_='type-place')
                rank = rank_elem.get_text(strip=True) if rank_elem else "N/A"
                
                # Extract name and link
                name_elem = item.find('h4', class_='type-fullname')
                if not name_elem:
                    continue
                    
                name_link = name_elem.find('a')
                if not name_link:
                    continue
                    
                name = name_link.get_text(strip=True)
                
                # Extract other data from the right side
                right_side = item.find('div', class_='pull-left')
                if not right_side:
                    continue
                
                
                # Extract city (second field)
                fields = right_side.find_all('div', class_='type-field')
                city = fields[1].get_text(strip=True) if len(fields) > 1 else "N/A"
                # Remove "City" prefix if present
                if city.startswith("City"):
                    city = city[4:].strip()
                
                # Extract total time - it's in the pull-right section
                pull_right = item.find('div', class_='pull-right')
                if pull_right:
                    time_elem = pull_right.find('div', class_='type-time')
                    if time_elem:
                        # Get text but skip the label
                        time_text = time_elem.get_text(strip=True)
                        # Remove "Total" label if present
                        if "Total" in time_text:
                            total_time = time_text.replace("Total", "").strip()
                        else:
                            total_time = time_text
                    else:
                        total_time = "N/A"
                else:
                    total_time = "N/A"
                
                # Skip if no valid data
                if not name or name == 'Name':
                    continue
                
                # Get athlete URL
                athlete_url = name_link.get('href')
                
                # Get detailed athlete data by following the name link
                athlete_details = self.get_athlete_details(athlete_url)
                
                athlete_data = {
                    'Rank': rank,
                    'Name': name,
                    'City': city,
                    'Total_Time': total_time,
                    'athlete_url': athlete_url,
                    **athlete_details
                }
                
                athletes.append(athlete_data)
                logger.info(f"Extracted data for: {name}")
                
            except Exception as e:
                logger.error(f"Error parsing athlete item: {e}")
                continue
        
        return athletes
    
    def get_athlete_details(self, athlete_url):
        """Get detailed athlete data from individual athlete page"""
        if not athlete_url:
            return {}
        
        try:
            # Make URL absolute
            full_url = urljoin(self.base_url, athlete_url)
            response = self.session.get(full_url, timeout=10)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # Extract age group
            age_group = self.extract_age_group(soup)
            
            # Extract division
            division = self.extract_division(soup)
            
            # Extract rank information
            rank_info = self.extract_rank_info(soup)
            
            # Extract workout times
            workout_times = self.extract_workout_times(soup)
            
            return {
                'Age_Group': age_group,
                'Division': division,
                **rank_info,
                **workout_times
            }
            
        except Exception as e:
            logger.error(f"Error fetching athlete details from {athlete_url}: {e}")
            return {}
    
    def extract_age_group(self, soup):
        """Extract age group from athlete page"""
        # Look for age group in various possible locations
        age_patterns = [
            r'Age Group:\s*([^<\n]+)',
            r'Age:\s*([^<\n]+)',
            r'(\d{2}-\d{2})',
            r'(\d{2}\+)'
        ]
        
        page_text = soup.get_text()
        for pattern in age_patterns:
            match = re.search(pattern, page_text, re.IGNORECASE)
            if match:
                return match.group(1).strip()
        
        return "Unknown"
    
    def extract_division(self, soup):
        """Extract division from athlete page"""
        try:
            # Look for the division in the table with class f-__event
            division_row = soup.find('tr', class_='f-__event')
            if division_row:
                division_cell = division_row.find('td', class_='f-__event')
                if division_cell:
                    division = division_cell.get_text(strip=True)
                    if division and division != 'N/A':
                        return division
            
            # Fallback: look for any table cell containing division info
            tables = soup.find_all('table')
            for table in tables:
                rows = table.find_all('tr')
                for row in rows:
                    cells = row.find_all(['td', 'th'])
                    for i, cell in enumerate(cells):
                        if 'Division' in cell.get_text():
                            # Look for the next cell which should contain the division name
                            if i + 1 < len(cells):
                                division = cells[i + 1].get_text(strip=True)
                                if division and division != 'N/A':
                                    return division
            
            return "Unknown"
            
        except Exception as e:
            logger.error(f"Error extracting division: {e}")
            return "Unknown"
    
    def extract_rank_info(self, soup):
        """Extract Rank (M/W) and Rank (AG) from athlete detail page"""
        try:
            rank_mw = "N/A"
            rank_ag = "N/A"
            
            # Look through all tables for rank information
            tables = soup.find_all('table')
            for table in tables:
                rows = table.find_all('tr')
                for row in rows:
                    cells = row.find_all(['td', 'th'])
                    if len(cells) >= 2:
                        first_cell = cells[0].get_text(strip=True)
                        second_cell = cells[1].get_text(strip=True)
                        
                        if first_cell == 'Rank (M/W)':
                            rank_mw = second_cell if second_cell and second_cell != '–' else "N/A"
                        elif first_cell == 'Rank (AG)':
                            rank_ag = second_cell if second_cell and second_cell != '–' else "N/A"
            
            return {
                'Rank_MW': rank_mw,
                'Rank_AG': rank_ag
            }
        except Exception as e:
            logger.error(f"Error extracting rank info: {e}")
            return {
                'Rank_MW': "N/A",
                'Rank_AG': "N/A"
            }
    
    
    def extract_workout_times(self, soup):
        """Extract individual workout times from athlete page"""
        workout_times = {}
        
        # Look for the splits table
        tables = soup.find_all('table')
        splits_table = None
        
        for table in tables:
            headers = table.find_all('th')
            if any('Split' in h.get_text() for h in headers):
                splits_table = table
                break
        
        if not splits_table:
            # Fallback to pattern matching if table not found
            return self._extract_workout_times_fallback(soup)
        
        # Extract data from the splits table
        rows = splits_table.find_all('tr')
        
        for row in rows[1:]:  # Skip header row
            cells = row.find_all(['td', 'th'])
            if len(cells) >= 2:
                split_name = cells[0].get_text(strip=True)
                time_value = cells[1].get_text(strip=True)
                


                # Map split names to our workout names
                if split_name == 'Running 1':
                    workout_times['Running_1'] = time_value
                elif split_name == 'Running 2':
                    workout_times['Running_2'] = time_value
                elif split_name == 'Running 3':
                    workout_times['Running_3'] = time_value
                elif split_name == 'Running 4':
                    workout_times['Running_4'] = time_value
                elif split_name == 'Running 5':
                    workout_times['Running_5'] = time_value
                elif split_name == 'Running 6':
                    workout_times['Running_6'] = time_value
                elif split_name == 'Running 7':
                    workout_times['Running_7'] = time_value
                elif split_name == 'Running 8':
                    workout_times['Running_8'] = time_value
                elif split_name == '1000m SkiErg':
                    workout_times['SkiErg_1000m'] = time_value
                elif split_name == '50m Sled Push':
                    workout_times['Sled_Push_50m'] = time_value
                elif split_name == '50m Sled Pull':
                    workout_times['Sled_Pull_50m'] = time_value
                elif split_name == '80m Burpee Broad Jump':
                    workout_times['Burpee_Broad_Jump_80m'] = time_value
                elif split_name == '1000m Row':
                    workout_times['Row_1000m'] = time_value
                elif split_name == '200m Farmers Carry':
                    workout_times['Farmers_Carry_200m'] = time_value
                elif split_name == '100m Sandbag Lunges':
                    workout_times['Sandbag_Lunges_100m'] = time_value
                elif split_name == 'Wall Balls':
                    workout_times['Wall_Balls'] = time_value
                elif split_name == 'Roxzone Time':
                    # Handle Roxzone Time - check if it's empty or dash
                    if time_value and time_value not in ['–', '-', '&ndash;', 'N/A', '']:
                        workout_times['Roxzone_Time'] = time_value
                    else:
                        workout_times['Roxzone_Time'] = "N/A"
        
        # Ensure all expected workouts are present
        expected_workouts = [
            'Running_1', 'Running_2', 'Running_3', 'Running_4', 'Running_5', 'Running_6', 'Running_7', 'Running_8',
            'SkiErg_1000m', 'Sled_Push_50m', 'Sled_Pull_50m', 'Burpee_Broad_Jump_80m',
            'Row_1000m', 'Farmers_Carry_200m', 'Sandbag_Lunges_100m', 'Wall_Balls', 'Roxzone_Time'
        ]
        
        for workout in expected_workouts:
            if workout not in workout_times:
                workout_times[workout] = "N/A"
        
        return workout_times
    
    def _extract_workout_times_fallback(self, soup):
        """Fallback method using pattern matching if table parsing fails"""
        workout_times = {}
        
        # Common HYROX workout names and their patterns
        workout_patterns = {
            'Running_1': [r'Running\s*1[:\s]*([0-9:]+)', r'Run\s*1[:\s]*([0-9:]+)'],
            'Running_2': [r'Running\s*2[:\s]*([0-9:]+)', r'Run\s*2[:\s]*([0-9:]+)'],
            'Running_3': [r'Running\s*3[:\s]*([0-9:]+)', r'Run\s*3[:\s]*([0-9:]+)'],
            'Running_4': [r'Running\s*4[:\s]*([0-9:]+)', r'Run\s*4[:\s]*([0-9:]+)'],
            'Running_5': [r'Running\s*5[:\s]*([0-9:]+)', r'Run\s*5[:\s]*([0-9:]+)'],
            'Running_6': [r'Running\s*6[:\s]*([0-9:]+)', r'Run\s*6[:\s]*([0-9:]+)'],
            'Running_7': [r'Running\s*7[:\s]*([0-9:]+)', r'Run\s*7[:\s]*([0-9:]+)'],
            'Running_8': [r'Running\s*8[:\s]*([0-9:]+)', r'Run\s*8[:\s]*([0-9:]+)'],
            'SkiErg_1000m': [r'1000m\s*SkiErg[:\s]*([0-9:]+)', r'SkiErg[:\s]*([0-9:]+)'],
            'Sled_Push_50m': [r'50m\s*Sled\s*Push[:\s]*([0-9:]+)', r'Sled\s*Push[:\s]*([0-9:]+)'],
            'Sled_Pull_50m': [r'50m\s*Sled\s*Pull[:\s]*([0-9:]+)', r'Sled\s*Pull[:\s]*([0-9:]+)'],
            'Burpee_Broad_Jump_80m': [r'80m\s*Burpee\s*Broad\s*Jump[:\s]*([0-9:]+)', r'Burpee\s*Broad\s*Jump[:\s]*([0-9:]+)'],
            'Row_1000m': [r'1000m\s*Row[:\s]*([0-9:]+)', r'Row[:\s]*([0-9:]+)'],
            'Farmers_Carry_200m': [r'200m\s*Farmers\s*Carry[:\s]*([0-9:]+)', r'Farmers\s*Carry[:\s]*([0-9:]+)'],
            'Sandbag_Lunges_100m': [r'100m\s*Sandbag\s*Lunges[:\s]*([0-9:]+)', r'Sandbag\s*Lunges[:\s]*([0-9:]+)'],
            'Wall_Balls': [r'Wall\s*Balls[:\s]*([0-9:]+)'],
            'Roxzone_Time': [r'Roxzone\s*Time[:\s]*([0-9:]+)']
        }
        
        page_text = soup.get_text()
        
        for workout, patterns in workout_patterns.items():
            for pattern in patterns:
                match = re.search(pattern, page_text, re.IGNORECASE)
                if match:
                    workout_times[workout] = match.group(1).strip()
                    break
            else:
                workout_times[workout] = "N/A"
        
        return workout_times
    
    def scrape_pages(self, max_pages=MAX_PAGES, division=DIVISION):
        """Scrape multiple pages of results"""
        division_text = f" for division: {division}" if division else ""
        logger.info(f"Starting to scrape {max_pages} pages{division_text}")
        
        for page_num in range(1, max_pages + 1):
            logger.info(f"Scraping page {page_num}...")
            
            html_content = self.get_page(page_num, division)
            if not html_content:
                logger.error(f"Failed to get page {page_num}")
                continue
            
            soup = BeautifulSoup(html_content, 'html.parser')
            athletes = self.parse_athlete_data(soup)
            
            if not athletes:
                logger.warning(f"No athletes found on page {page_num}")
                break
            
            self.athletes_data.extend(athletes)
            logger.info(f"Found {len(athletes)} athletes on page {page_num}")
            
            # Be respectful with requests
            time.sleep(1)
        
        logger.info(f"Scraping completed. Total athletes found: {len(self.athletes_data)}")
        return self.athletes_data
    
    def save_to_csv(self, filename="hyrox_results.csv"):
        """Save scraped data to CSV file"""
        if not self.athletes_data:
            logger.warning("No data to save")
            return
        
        df = pd.DataFrame(self.athletes_data)
        df.to_csv(filename, index=False)
        logger.info(f"Data saved to {filename}")
        print(f"Data saved to {filename}")
        print(f"Total records: {len(df)}")
        print(f"Columns: {list(df.columns)}")
    
    def print_summary(self):
        """Print a summary of the scraped data"""
        if not self.athletes_data:
            print("No data available")
            return
        
        df = pd.DataFrame(self.athletes_data)
        print("\n=== HYROX Results Summary ===")
        print(f"Total athletes: {len(df)}")
        print(f"Unique cities: {df['City'].nunique()}")
        print(f"Age groups: {df['Age_Group'].value_counts().to_dict()}")
        
        print("\n=== Top 10 Athletes ===")
        top_10 = df.head(10)[['Rank', 'Name', 'City', 'Total_Time', 'Age_Group']]
        print(top_10.to_string(index=False))

def main():
    """Main function to run the scraper"""
    scraper = HyroxScraper()
    


    try:
        # Scrape results using configuration parameters
        athletes_data = scraper.scrape_pages(max_pages=MAX_PAGES, division=DIVISION)
        
        if athletes_data:
            # Save to CSV
            scraper.save_to_csv(OUTPUT_FILE)
            
            # Print summary
            scraper.print_summary()
        else:
            print("No data was scraped. Please check the website and try again.")
    
    except Exception as e:
        logger.error(f"An error occurred: {e}")
        print(f"Error: {e}")

if __name__ == "__main__":
    main()
