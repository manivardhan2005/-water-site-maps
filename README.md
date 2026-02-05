# Water Utility Website Crawler

This project crawls 5 water utility websites to extract URLs and build a hierarchical tree structure.

## Requirements

- Python 3.8+
- Scrapy
- Playwright
- Anytree

## Installation

1. Install dependencies:
   ```bash
   pip install scrapy scrapy-playwright anytree
   playwright install
   ```

## Usage

1. Open a terminal (PowerShell or CMD) in the project root.
2. Run the master script to crawl all sites and generate trees:
   ```powershell
   ./water_crawler/run_all.ps1
   ```

   Or run individual spiders:
   ```bash
   cd water_crawler
   scrapy crawl dc_water -O ../dc_water.jsonl
   ```

3. Visualizations and JSON structures will be saved in the root directory:
   - `*_tree.txt`: ASCII tree visualization
   - `*_structure.json`: Hierarchical JSON data

## Project Structure

- `water_crawler/spiders/`: Spider definitions
  - `dc_water.py`: DC Water
  - `wssc_water.py`: WSSC Water
  - `loudoun_water.py`: Loudoun Water (Respects 10s delay)
  - `nwc_sa.py`: NWC Saudi Arabia
  - `pw_water.py`: Prince William Water (Uses Playwright for access)
- `scripts/visualize_tree.py`: Post-processing script to build trees
- `run_all.ps1`: Automation script

## Notes

- **Prince William Water**: This site aggressively blocks bots. The spider uses Playwright to mimic a real browser instance.
- **Loudoun Water**: Has a `Crawl-delay: 10` in robots.txt, so crawling will be slow.
- **Exclusions**: The spiders respect `robots.txt` rules.
