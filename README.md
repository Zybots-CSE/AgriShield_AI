# AgriShield_AI -
Agentic Part of AgriShield 

## Current pipeline: supplied Sri Lankan data only

`sample_input.py` now uses an offline reference pipeline, with no pretrained model,
Kaggle training rows, network requests, or third-party Python dependencies. It reads
only these local sources:

- `Data/ml_training/srilankan_crop_nutrient_benchmarks.csv`: 21 crop reference profiles.
- `Data/administrative/srilanka_gnd_soil_aer_mapping.csv`: 10,834 source location rows.

From the repository root:

```powershell
python sample_input.py
python -m unittest discover -s tests -p test_local_pipeline.py -v
```

Edit `reading` in `sample_input.py`, or supply a JSON file:

```powershell
python sample_input.py --input examples/local_reading.json --limit 5
```

The example file contains an illustrative reading and a location present in the
provided mapping; it is not a measured farm observation. Generated files:

- `artifacts/local_pipeline/transformed_reference.json`: normalized crop/location
  records, numeric reference values, source row counts, and SHA-256 hashes.
- `artifacts/local_pipeline/recommendation.json`: input, matched location, crop
  reference checks, ranking distances, rejected profiles, and missing-data warnings.

Processing: validate and normalize the CSVs, resolve exact district/GN/optional AI
range, filter rice reference variants by known climate group and water regime,
check pH/EC against the local table, then rank remaining profiles by reference-match
percentage. Ties use temperature distance, humidity distance, and crop ID. Unknown or ambiguous
locations produce errors rather than external lookups. Original files are unchanged.

This is reference matching, not trained AI or a suitability probability. The tables
contain targets and reference ranges, not labeled farm outcomes. N/P/K are **not**
compared to fertilizer application targets, and rainfall is **not** scored because
its reference period is unspecified. Missing EC is reported rather than invented.
Non-rice regional eligibility, drainage checks, economic ranking, and fertilizer
prescriptions are not implemented by this pipeline. The source tables still require
independent agronomic review. No other `Data/` files are read by this entry point.

The terminal prints each crop's **reference-match percentage** and input coverage
(for example, `98.75% (4/4 inputs assessed)`). The report saves `reference_match_pct`,
`match_components`, and `match_coverage`. This is an explicit heuristic, not a
growth, yield, or success prediction:

- Available pH and EC checks contribute 100% when passed, 0% when failed. Failed
  profiles are excluded from recommendations.
- Temperature contributes 100% inside its reference range. Outside, the score
  decreases linearly to zero over one reference-range width.
- Humidity contributes `100 - absolute difference in percentage points`.
- The overall percentage is the equal mean of available components. Missing
  readings are excluded and listed separately; no available components means
  `unavailable`. A 100% score with only 1/4 inputs assessed is incomplete evidence.
- Location/water-regime filters affect eligibility, not the percentage. N/P/K,
  rainfall, drainage, and other unimplemented checks do not contribute.

## Legacy TabPFN experiment (separate from the current pipeline)

The commands below describe the earlier Kaggle-based experiment. They are not used
by the current `sample_input.py`. The current local pipeline needs neither CPU nor
CUDA PyTorch; its run commands are above.

See [the implementation plan and test commands](tabpfn_implementation_plan.md).
The `crop_ml` module validates the existing 22-crop dataset and benchmarks TabPFN
against Random Forest. Dataset-only checks: `python -m unittest discover -s tests -v`.

### Legacy TabPFN on Windows: setup

Run these PowerShell commands from this repository's root. Use standard Windows
CPython (not MSYS Python). If `.venv-tabpfn` already exists, skip its creation.

```powershell
py -3.14 -m venv .venv-tabpfn
.\.venv-tabpfn\Scripts\python.exe -m pip install -r requirements-tabpfn.txt
```

Choose CPU or NVIDIA GPU setup below. No virtual environment activation is required
because the commands use the environment's Python directly.

### CPU

Install the CPU build of PyTorch:

```powershell
.\.venv-tabpfn\Scripts\python.exe -m pip install --force-reinstall torch --index-url https://download.pytorch.org/whl/cpu
```

Run the earlier small dataset benchmark:

```powershell
.\.venv-tabpfn\Scripts\python.exe -m crop_ml.benchmark --model tabpfn --smoke --device cpu
```

CPU inference can be slow, especially for the full dataset and 22-class wrapper.

### NVIDIA RTX GPU (CUDA)

Check that Windows recognizes your GPU:

```powershell
nvidia-smi
```

Install CUDA-enabled PyTorch in the same environment. This replaces a CPU-only
installation; the download can be large. CUDA 12.8 packages are available for
Windows Python 3.14. For other hardware or driver configurations, use the
[official PyTorch installation selector](https://pytorch.org/get-started/locally/).

```powershell
.\.venv-tabpfn\Scripts\python.exe -m pip install --force-reinstall torch --index-url https://download.pytorch.org/whl/cu128
```

Verify CUDA access before running the model:

```powershell
.\.venv-tabpfn\Scripts\python.exe -c "import torch; print('PyTorch:', torch.__version__); print('CUDA available:', torch.cuda.is_available()); print(torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'GPU unavailable')"
```

Expect `CUDA available: True` and your NVIDIA GPU name. Run the legacy GPU benchmark:

```powershell
$env:HF_HUB_DISABLE_XET = '1'
.\.venv-tabpfn\Scripts\python.exe -m crop_ml.benchmark --model tabpfn --smoke --device cuda
```

Monitor GPU usage in another terminal with `nvidia-smi -l 1`. If CUDA is unavailable,
check the PyTorch build and NVIDIA driver. If GPU memory runs out, close other GPU
applications or switch to the CPU instructions.

### Output and troubleshooting

- These legacy benchmarks evaluate the earlier crop-label classifier; the current
  `sample_input.py` does not load that classifier.
- The benchmark writes `artifacts/tabpfn/benchmark.json`. Successful execution has
  `run_status: "completed"` and a `tabpfn` entry under `results`. Remove `--smoke`
  for the full comparison dataset; use `--model all` to include Random Forest.
- First use downloads model weights; later runs reuse the local cache. The earlier
  checkpoint download stalled, so end-to-end TabPFN inference has not yet been
  verified in this repository. GPU acceleration does not speed up that download.
- If downloads stall, keep `HF_HUB_DISABLE_XET` enabled and optionally set
  `$env:HF_HUB_DOWNLOAD_TIMEOUT = '30'` and `$env:HF_HUB_ETAG_TIMEOUT = '15'` before
  retrying. These are individual network request timeouts, not a total runtime limit.
- The CPU and CUDA installs change the PyTorch build from the original resolved
  lockfile. After a working setup, record it with
  `.\.venv-tabpfn\Scripts\python.exe -m pip freeze > requirements-tabpfn-local.txt`.
- Predictions are experimental crop-label probabilities, not validated agronomic
  suitability percentages. Input units and rainfall period must match the training data.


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

