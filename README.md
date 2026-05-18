# ML Ad Analyzer

Análisis de anuncios de Mercado Libre con IA (Claude). Evalúa título, descripción, fotos, precio, palabras clave y atributos, y devuelve una puntuación de 0 a 100 con recomendaciones concretas.

## Características

- Análisis individual vía interfaz web
- Análisis masivo desde la UI (importar CSV, exportar resultados)
- CLI para procesar lotes grandes desde terminal
- API REST lista para integraciones

## Setup

```bash
git clone https://github.com/TU_USUARIO/ml-ad-analyzer
cd ml-ad-analyzer

pip install -r requirements.txt

cp .env.example .env
# Editar .env y agregar tu ANTHROPIC_API_KEY

uvicorn main:app --reload
```

Abrir http://localhost:8000

## API

### Análisis individual

```bash
POST /analyze
Content-Type: application/json

{ "url": "https://www.mercadolibre.com.ar/..." }
```

### Análisis masivo (JSON)

```bash
POST /analyze/bulk
Content-Type: application/json

{ "urls": ["url1", "url2"], "concurrency": 3 }
```

### Análisis masivo (descarga CSV)

```bash
POST /analyze/bulk/csv
Content-Type: application/json

{ "urls": ["url1", "url2"] }
```

## CLI — Análisis en lote

Ideal para cientos de anuncios sin abrir el browser.

```bash
# Desde un CSV con columna "url"
python bulk/batch_analyze.py mis_anuncios.csv

# Especificar columna, concurrencia y formato
python bulk/batch_analyze.py productos.csv \
  --url-column listing_url \
  --concurrency 5 \
  --format json \
  --output resultados.json
```

### Formato del CSV de entrada

```csv
url,nombre
https://www.mercadolibre.com.ar/producto-1,Producto A
https://www.mercadolibre.com.ar/producto-2,Producto B
```

### Formato del CSV de salida

| url | product_name | overall_score | title_score | description_score | photos_score | pros | cons | recommendations |
|-----|-------------|--------------|------------|------------------|-------------|------|------|----------------|

## Estructura

```
ml-ad-analyzer/
├── main.py              # FastAPI app + endpoints
├── analyzer.py          # Lógica de análisis con Claude
├── requirements.txt
├── .env.example
├── frontend/
│   └── index.html       # UI web (individual + masivo)
└── bulk/
    └── batch_analyze.py # CLI para lotes grandes
```

## Respuesta del análisis

```json
{
  "product_name": "iPhone 14 Pro 256GB Space Black",
  "category": "Celulares y Teléfonos > Apple",
  "seller": "apple_store_oficial",
  "price": "$1.299.999",
  "overall_score": 82,
  "dimensions": {
    "title":       { "score": 9, "label": "Título" },
    "description": { "score": 7, "label": "Descripción" },
    "photos":      { "score": 8, "label": "Fotografías" },
    "price":       { "score": 7, "label": "Precio" },
    "keywords":    { "score": 9, "label": "Palabras clave" },
    "category":    { "score": 8, "label": "Atributos" }
  },
  "pros": ["Título con especificaciones claras", "..."],
  "cons": ["Descripción sin tabla de especificaciones", "..."],
  "recommendations": ["Agregar tabla comparativa", "..."]
}
```
