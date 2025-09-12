# HYROX Results Scraper

A Python script to scrape athlete data from the HYROX results website, including names, cities, age groups, and workout times.

## Features

- Scrapes multiple pages of HYROX results
- Filters by division (HYROX, HYROX PRO, etc.)
- Extracts athlete details including:
  - Name, City, Age Group
  - All workout times (Running 1-4, SkiErg, Sled Push/Pull, etc.)
  - Total time and ranking
- Saves data to CSV format
- Includes error handling and logging

## Installation

1. Install required dependencies:
```bash
pip install -r requirements.txt
```

## Usage

### Basic Usage

Run the main scraper script:
```bash
python hyrox_scraper.py
```

This will scrape the first 10 pages of HYROX division results and save them to `hyrox_results.csv`.

### Test the Scraper

Run the test script to verify everything works:
```bash
python test_hyrox_scraper.py
```

### Custom Usage

You can also use the scraper programmatically:

```python
from hyrox_scraper import HyroxScraper

# Create scraper instance
scraper = HyroxScraper()

# Scrape specific number of pages
athletes_data = scraper.scrape_pages(max_pages=5, division="HYROX")

# Save to CSV
scraper.save_to_csv("my_results.csv")

# Print summary
scraper.print_summary()
```

## Output

The scraper generates a CSV file with the following columns:

- `Rank`: Athlete's ranking
- `Name`: Athlete's name
- `Nationality`: Country code
- `Bib_Number`: Race bib number
- `City`: Race location
- `Total_Time`: Total race time
- `Age_Group`: Athlete's age group
- `Running_1`, `Running_2`, `Running_3`, `Running_4`: Individual run times
- `SkiErg_1000m`: 1000m SkiErg time
- `Sled_Push_50m`: 50m Sled Push time
- `Sled_Pull_50m`: 50m Sled Pull time
- `Burpee_Broad_Jump_80m`: 80m Burpee Broad Jump time
- `Row_1000m`: 1000m Row time
- `Farmers_Carry_200m`: 200m Farmers Carry time
- `Sandbag_Lunges_100m`: 100m Sandbag Lunges time
- `Wall_Balls`: Wall Balls time

## Notes

- The scraper includes delays between requests to be respectful to the server
- Some athlete details may not be available if individual athlete pages are not accessible
- The script handles various error conditions and logs progress
- Results are filtered to only include the specified division (default: HYROX)

## Requirements

- Python 3.7+
- requests
- beautifulsoup4
- pandas
- lxml

