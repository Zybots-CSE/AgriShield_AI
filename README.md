# AgriShield_AI -
Agentic Part of AgriShield 

## Experimental TabPFN crop scoring

See [the implementation plan and test commands](tabpfn_implementation_plan.md).
The `crop_ml` module validates the existing 22-crop dataset and benchmarks TabPFN
against Random Forest. Dataset-only checks: `python -m unittest discover -s tests -v`.


# Project Setup

## 1. Create the folders

```bash
mkdir crop-suitability && cd crop-suitability
mkdir -p data/raw data/raw/weather_cache data/raw/scraped data/processed
mkdir -p collectors artifacts
touch collectors/__init__.py
```

## 2. Virtual environment

```bash
python -m venv .venv
# Linux/macOS
source .venv/bin/activate
# Windows
.venv\Scripts\activate
```

## 3. `requirements.txt`

```
numpy
pandas
scikit-learn>=1.2
torch
joblib
requests
beautifulsoup4
lxml
pdfplumber
```

```bash
pip install -r requirements.txt
pip freeze > requirements.lock.txt   # exact versions for later
```

## 4. Final layout

```
crop-suitability/
├── requirements.txt
├── crop_model.py              # step 9
├── train.py                   # step 9
├── build_dataset.py           # step 7
├── validate_dataset.py        # step 8
├── collectors/
│   ├── __init__.py
│   ├── weather.py             # step 4
│   ├── soil.py                # step 5
│   └── scrape.py              # step 6
├── data/
│   ├── raw/
│   │   ├── farms.csv
│   │   ├── crop_seasons.csv
│   │   ├── soil_lab.csv
│   │   ├── weather_cache/
│   │   └── scraped/
│   └── processed/crop_outcomes.csv
└── artifacts/
```

