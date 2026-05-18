# ML Ad Analyzer

AI-powered Mercado Libre listing analyzer built with Claude. Scores listings across title, description, photos, price, keywords, and attributes — returning a 0–100 score with actionable recommendations.

## Features

- Single listing analysis via web UI
- Bulk analysis from the UI (import CSV, export results)
- CLI for processing large batches from the terminal
- REST API ready for integrations

## Setup

```bash
git clone https://github.com/YOUR_USERNAME/ml-ad-analyzer
cd ml-ad-analyzer

pip install -r requirements.txt

cp .env.example .env
# Edit .env and add your ANTHROPIC_API_KEY

uvicorn main:app --reload
```

Open http://localhost:8000

## API

### Single listing

```bash
POST /analyze
Content-Type: application/json

{ "url": "https://www.mercadolibre.com.ar/..." }
```

### Bulk analysis (JSON response)

```bash
POST /analyze/bulk
Content-Type: application/json

{ "urls": ["url1", "url2"], "concurrency": 3 }
```

### Bulk analysis (CSV download)

```bash
POST /analyze/bulk/csv
Content-Type: application/json

{ "urls": ["url1", "url2"] }
```

## CLI — Batch analysis

Best for hundreds of listings without opening a browser.

```bash
# From a CSV with a "url" column
python bulk/batch_analyze.py my_listings.csv

# Custom column, concurrency, and format
python bulk/batch_analyze.py products.csv \
  --url-column listing_url \
  --concurrency 5 \
  --format json \
  --output results.json
```

### Input CSV format

```csv
url,name
https://www.mercadolibre.com.ar/product-1,Product A
https://www.mercadolibre.com.ar/product-2,Product B
```

### Output CSV columns

| url | product_name | overall_score | title_score | description_score | photos_score | pros | cons | recommendations |
|-----|-------------|--------------|------------|------------------|-------------|------|------|----------------|

## Project structure

```
ml-ad-analyzer/
├── main.py              # FastAPI app + endpoints
├── analyzer.py          # Core analysis logic with Claude
├── requirements.txt
├── .env.example
├── frontend/
│   └── index.html       # Web UI (single + bulk modes)
└── bulk/
    └── batch_analyze.py # CLI for large batches
```

## Response format

```json
{
  "product_name": "iPhone 14 Pro 256GB Space Black",
  "category": "Cell Phones > Apple",
  "seller": "apple_store_official",
  "price": "$1,299,999",
  "overall_score": 82,
  "dimensions": {
    "title":       { "score": 9, "label": "Title" },
    "description": { "score": 7, "label": "Description" },
    "photos":      { "score": 8, "label": "Photos" },
    "price":       { "score": 7, "label": "Price" },
    "keywords":    { "score": 9, "label": "Keywords" },
    "category":    { "score": 8, "label": "Attributes" }
  },
  "pros": ["Clear title with full specs", "..."],
  "cons": ["Description lacks a spec table", "..."],
  "recommendations": ["Add a comparison table", "..."]
}
```

## 💸 Donations
If you'd like to support this project:
- 🇦🇷 ARS (Argentina)  
  Alias: `lazaro.503.alaba.mp`
- 🌎 USD (Argentina only, local transfers)  
  Alias: `ahogada.duras.foca`
