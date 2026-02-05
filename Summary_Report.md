# Water Utility Crawler Summary Report

## Overview
This project extracted publicly accessible URLs from five water utility websites and organized them into hierarchical tree structures.

## Results

| Website | URL | Pages Found | Status | Output Files |
|---------|-----|-------------|--------|--------------|
| **DC Water** | `dcwater.com` | ~630 | Completed | `dc_water_tree_interactive.html`, `dc_water.jsonl` |
| **WSSC Water** | `wsscwater.com` | ~160 | Completed | `wssc_water_tree_interactive.html`, `wssc_water.jsonl` |
| **Loudoun Water** | `loudounwater.org` | ~160 | Completed | `loudoun_water_tree_interactive.html`, `loudoun_water.jsonl` |
| **NWC Saudi Arabia** | `nwc.com.sa` | ~38 | Completed | `nwc_sa_tree_interactive.html`, `nwc_sa.jsonl` |
| **Prince William Water** | `princewilliamwater.org` | ~1 | Partial | `pw_water_tree_interactive.html` |

## Visualizations
Interactive HTML trees have been generated for each site. Open the `*_tree_interactive.html` files in a web browser.
- **Features**:
  - Click nodes to expand/collapse (default: collapsed beyond depth 2).
  - Zoom and Pan support.
  - Hover to see full titles.

## Notes & Issues
- **Prince William Water**: The site has strict anti-crawling measures (WAF). The crawler managed to access the homepage but further deep crawling was limited.
- **Loudoun Water**: Crawled slowly (10s delay) as required by `robots.txt`.
- **NWC**: Structure appears relatively flat or smaller exposed footprint.

## How to Run
See `README.md` for full instructions.
To regenerate trees:
```bash
python water_crawler/scripts/visualize_tree.py <file.jsonl>
```
