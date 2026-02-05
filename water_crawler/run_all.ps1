# Run crawlers and save output to jsonl files
cd water_crawler

echo "Crawling DC Water..."
scrapy crawl dc_water -O ../dc_water.jsonl

echo "Crawling WSSC Water..."
scrapy crawl wssc_water -O ../wssc_water.jsonl

echo "Crawling Loudoun Water..."
scrapy crawl loudoun_water -O ../loudoun_water.jsonl

echo "Crawling NWC..."
scrapy crawl nwc_sa -O ../nwc_sa.jsonl

echo "Crawling Prince William Water..."
scrapy crawl pw_water -O ../pw_water.jsonl

cd ..
echo "Generating Trees..."
python scripts/visualize_tree.py dc_water.jsonl
python scripts/visualize_tree.py wssc_water.jsonl
python scripts/visualize_tree.py loudoun_water.jsonl
python scripts/visualize_tree.py nwc_sa.jsonl
python scripts/visualize_tree.py pw_water.jsonl

echo "Done."
