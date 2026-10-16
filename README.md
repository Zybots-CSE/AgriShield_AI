# AgriShield_AI -
Agentic Part of AgriShield 

## Experimental TabPFN crop scoring

See [the implementation plan and test commands](tabpfn_implementation_plan.md).
The `crop_ml` module validates the existing 22-crop dataset and benchmarks TabPFN
against Random Forest. Dataset-only checks: `python -m unittest discover -s tests -v`.

### Run TabPFN on Windows: setup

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

In `sample_input.py`, set:

```python
model = build_tabpfn(device="cpu", seed=42)
```

Edit the seven values in its `reading` dictionary, then run:

```powershell
$env:HF_HUB_DISABLE_XET = '1'
.\.venv-tabpfn\Scripts\python.exe sample_input.py
```

To run the small dataset benchmark instead:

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

Expect `CUDA available: True` and your NVIDIA GPU name. In `sample_input.py`, set:

```python
model = build_tabpfn(device="cuda", seed=42)
```

Then run your input or the small GPU benchmark:

```powershell
$env:HF_HUB_DISABLE_XET = '1'
.\.venv-tabpfn\Scripts\python.exe sample_input.py
# Alternative: evaluate a small holdout containing all 22 crop classes.
.\.venv-tabpfn\Scripts\python.exe -m crop_ml.benchmark --model tabpfn --smoke --device cuda
```

Monitor GPU usage in another terminal with `nvidia-smi -l 1`. If CUDA is unavailable,
check the PyTorch build and NVIDIA driver. If GPU memory runs out, close other GPU
applications or switch to the CPU instructions.

### Output and troubleshooting

- `sample_input.py` prints the top three crop labels and model probabilities.
  It reloads the model each run and currently prints only after inference finishes.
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

