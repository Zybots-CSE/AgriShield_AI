# TabPFN Stage 2 implementation and verification

## Scope and implementation

Branch: `feature/tabpfn-crop-scoring`.

1. Validate the existing CSV: required columns, finite numeric inputs, labels,
   and duplicate feature vectors. Reject duplicates before splitting to avoid leakage.
2. Use explicit TabPFN V2 weights rather than a changing default checkpoint.
   Wrap its ten-class classifier with Prior Labs `ManyClassClassifier` to cover
   all 22 crops. This adds inference cost; measure it on the deployment hardware.
3. Use a deterministic stratified 80/20 split. Compare Random Forest and TabPFN
   on exactly the same rows. A smoke run uses ten rows per crop, not fewer crops.
4. Write a JSON report containing dataset hash, package versions, split indices,
   per-class metrics, top-three predictions, accuracy, macro-F1, log loss, and timing.
5. Keep this as an experimental scoring module. Connect to Stage 1 and economic
   ranking only after validating local crop taxonomy, measurement units, and data.

## Windows setup

Use a standard Windows CPython 3.12 or newer installation (not an MSYS Python).
Run from the repository root in PowerShell. First use requires network access to
download packages and model weights; subsequent local inference uses cached weights.
Check the V2 weight license before distributing or deploying the model.

```powershell
py -3.12 -m venv .venv-tabpfn
.\.venv-tabpfn\Scripts\python.exe -m pip install --upgrade pip
.\.venv-tabpfn\Scripts\python.exe -m pip install -r requirements-tabpfn.txt
.\.venv-tabpfn\Scripts\python.exe -m pip freeze > artifacts-tabpfn-environment.txt
```

The requirements pin the direct dependencies; the generated environment file
records exact resolved versions. For NVIDIA GPU use, install the CUDA PyTorch build
appropriate for the machine using https://pytorch.org/get-started/locally/.

## How to check

Dataset tests require only Python and do not download a model:

```powershell
python -m unittest discover -s tests -v
```

Actual model smoke test, retaining all classes:

```powershell
.\.venv-tabpfn\Scripts\python.exe -m crop_ml.benchmark --model tabpfn --smoke --device cpu --output artifacts/tabpfn/smoke.json
```

Full comparison (1,760 training and 440 held-out rows):

```powershell
.\.venv-tabpfn\Scripts\python.exe -m crop_ml.benchmark --model all --device cpu --output artifacts/tabpfn/full.json
```

Use `--device cuda` for an NVIDIA GPU. The CPU override permits running V2 beyond
its conservative default CPU sample guard; the full many-class run can be slow.
To test the comparison machinery without downloading TabPFN weights:

```powershell
.\.venv-tabpfn\Scripts\python.exe -m crop_ml.benchmark --model random-forest --smoke --output artifacts/tabpfn/baseline-smoke.json
```

Successful model execution exits with code zero, prints metrics, and writes the report.
The report's `run_status` must be `completed`; a partial comparison may contain
baseline results while still showing `running` if a later model was interrupted.
Inspect `results` for accuracy, macro-F1, top-three accuracy, log loss, and timing;
inspect `per_class` for weak crops. Compare models using the full report, not smoke
accuracy. No fixed accuracy is promised. Dependency, checkpoint, or authentication
failures must be resolved; they must not be treated as successful inference tests.

If Hugging Face checkpoint downloads stall, retry with ordinary HTTP transport:

```powershell
$env:HF_HUB_DISABLE_XET = '1'
$env:HF_HUB_DOWNLOAD_TIMEOUT = '30'
$env:HF_HUB_ETAG_TIMEOUT = '15'
.\.venv-tabpfn\Scripts\python.exe -m crop_ml.benchmark --model tabpfn --smoke --output artifacts/tabpfn/tabpfn-smoke.json
```

These settings bound individual network requests, not the complete benchmark.
The checkpoint is cached under `%APPDATA%/tabpfn` on Windows. Do not commit weights.

## Acceptance and next work

- Dataset tests pass and all 22 classes remain represented in train and test.
- TabPFN produces finite, nonnegative, normalized probability rows.
- The full comparison reports both models on identical held-out records.
- Select a model based on held-out quality and deployment latency/memory. This
  script measures elapsed time, not peak memory; measure memory on the target host.
- Resolve source N/P/K units before accepting sensor values. This CSV does not
  include EC, moisture, GPS, or drainage, so these remain outside this model.
- Validate on independently collected Sri Lankan farm records before claiming
  local suitability. Crop-label probabilities are not agronomic suitability percentages.
- Keep physiological rules and economic calculations explicit. A classifier cannot
  supply evidence for crops absent from its training labels.

## Sources

- https://github.com/PriorLabs/TabPFN — version selection, hardware, weight licensing.
- https://github.com/PriorLabs/tabpfn-extensions — many-class wrapper.
