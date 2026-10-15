# AgriShield — Pre-Harvest Agricultural Guide
## Step-by-step implementation plan using PyTorch

**Scope:** Sri Lanka crop suitability and cultivation guide, irrigation/flood-risk decision support, verified fertilizer lookup, soil-test interpretation, and a farmer-facing API. **Post-harvest storage is out of scope.**

**Proposed stack:** Python 3.11+, PyTorch, pandas, scikit-learn (evaluation/preprocessing only), FastAPI, PostgreSQL, Spring Boot, React; ESP32 field nodes can supply sensor readings through the main backend.

> **Important data caveat:** The Gemini text provides a *catalog description*, not the actual CSV/JSON files. The claimed counts (113, 22, 7, 14,022), data quality, source provenance, soil thresholds, and spatial mappings have **not been verified as datasets**. Do not train on them until you obtain the files, inspect the records and reconcile every fertilizer package against the applicable DOA/RRDI/HORDI source. The official DOA pages linked at the end are authoritative *reference pages*, not proof that the mentioned compiled CSV files exist or are accurate.

---

## 1. What the application should do

A farmer enters or selects:

- location (district and, where verified, DS/GN or mapped agro-ecological zone);
- land area (acres or hectares);
- season, field establishment/planting date;
- water regime (irrigated/rainfed/upland where relevant);
- soil test values **with test method and laboratory date**, if available;
- optional ESP32 sensor readings (soil moisture, rainfall, temperature, field water level);
- intended crop or an option to request crop suggestions.

The application outputs:

1. **Crop suitability shortlist** with explanation and uncertainty, *only if a defensible labeled training set exists*; otherwise a transparent rule-based list.
2. **Cultivation-stage calendar** for the chosen crop, using verified agronomic reference data.
3. **Fertilizer schedule** with stage, timing, dose per hectare, scaled farm quantity and source link, looked up from audited DOA/RRDI/HORDI tables.
4. **Soil test flags**, based on crop-appropriate, test-method-specific agronomist-approved thresholds. Never treat one national range as universally correct.
5. **Irrigation and excess-water guidance**: threshold-based first, then ML only after enough time-series observations and labels exist.
6. **Warnings** when inputs are missing, recommendations are unsupported, soil readings contradict expected conditions, or human review is required.

**Do not make automatic fertilizer dispensing a feature of this prototype.** Treat outputs as decision support to be checked with an agriculture extension officer or qualified agronomist.

---

## 2. AI versus deterministic rules: the boundary

| Function | Initial implementation | Optional PyTorch stage | Why |
|---|---|---|---|
| Crop suggestion | Verified agronomic suitability rules | Crop ranking neural network | Only train with real suitability/outcome labels |
| Crop/variety selection | Farmer choice + verified list | Ranking model | Avoid pretending a policy table is labeled ML data |
| Fertilizer dosage | **Exact source-backed table lookup** | **No generative dose predictor** | These 113 proposed schedule rows are reference records, not training outcomes |
| Soil adjustment | Method-specific audited rules + review | Predictive model only after ground truth | Soil thresholds vary with test method/crop |
| Irrigation need | Sensors + bounded controller | Binary classifier/forecasting network | Requires future water-stress labels |
| Flood/excess water | Level-based fail-safe rules | Forecasting network | Local safety must not rely on network or AI |
| Farmer explanation | Traceable templates, selected source rows | Optional local language UI | Keep quantities and reasoning auditable |

**Avoid data leakage and circular targets.** If you define “best crop” solely using the same fertilizer-table fields you feed to a model, the model learns the table—not crop suitability. A legitimate crop recommendation model needs observed crop performance, suitability ratings from domain experts, or independently generated labels with clearly stated limits.

---

## 3. Repository layout

```text
agrishield/
├── ai-service/
│   ├── data/
│   │   ├── raw/                 # Original files, unchanged
│   │   ├── verified/            # Audited recommendations and mappings
│   │   ├── processed/           # Training matrices and metadata
│   │   └── samples/             # Tiny synthetic fixtures, tests only
│   ├── configs/
│   │   └── feature_config.json
│   ├── src/
│   │   ├── validate_catalog.py
│   │   ├── fertilizer_lookup.py
│   │   ├── features.py
│   │   ├── dataset.py
│   │   ├── crop_model.py
│   │   ├── train_crop.py
│   │   ├── infer_crop.py
│   │   ├── irrigation_model.py
│   │   ├── train_irrigation.py
│   │   ├── soil_rules.py
│   │   ├── safety.py
│   │   └── api.py
│   ├── artifacts/               # weights, vocabularies, scalers, metrics
│   ├── tests/
│   ├── requirements.txt
│   └── README.md
├── backend/                      # Spring Boot + PostgreSQL
├── firmware/                     # ESP32 sensor and actuator firmware
├── frontend/                     # React dashboard
└── docs/                         # Source register + validation reports
```

## 4. Environment setup

```bash
mkdir -p agrishield/ai-service/{data/{raw,verified,processed,samples},configs,src,artifacts,tests}
cd agrishield/ai-service
python -m venv .venv
# Linux/macOS:
source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
```

For CPU development, install the current compatible PyTorch build using the official selector at https://pytorch.org/get-started/locally/ (choose CUDA only when appropriate). Then:

```bash
pip install pandas numpy scikit-learn pydantic fastapi 'uvicorn[standard]' \
  sqlalchemy psycopg[binary] joblib pytest httpx python-dotenv
python -c "import torch; print(torch.__version__); print(torch.cuda.is_available())"
```

Pin exact tested package versions in `requirements.txt` or a lockfile before the final demo. Never load unknown third-party PyTorch checkpoint files.

---

## 5. Obtain and verify the agricultural files (**must happen before training**)

Expected filenames from the supplied catalog:

```text
data/raw/sri_lanka_fertilizer_recommendation_dataset.csv
data/raw/sri_lanka_fertilizer_recommendation_dataset.json
data/raw/sri_lanka_fertilizer_season_totals.csv
data/raw/sri_lanka_soil_fertility_parameters.csv
# GND/ASC hierarchy data is separately needed and must be checked for legality, freshness and completeness.
```

Checklist:

1. Obtain the **actual files**, origin/author, creation date and citation/license information.
2. Record a source URL **per fertilizer row**, and an `effective_date` or dataset version.
3. Check for missing values, duplicate keys, unexpected stages, invalid negative quantities, unit mismatches and contradiction with published tables.
4. Reconcile stage sums against seasonal totals; `Total Season` rows **must not** be counted as application events.
5. For each crop package use a compound key such as `(crop_name, zone, water_regime, variety_lifespan, district_scope, package_version)`; stage is a separate key.
6. Preserve a distinction between `0` (explicit zero), `NULL` (unknown/not documented), and not-applicable.
7. Audit the fertilizer amount and stage date against the **specific reference page**; some published schedules say "2 weeks", while the catalog claims fixed days.
8. Check whether there are **newer recommendations**, revised product formulations, and exceptions. Current DOA pages are your basis, but not proof of today's regulatory or field advice.
9. Have an agricultural-domain reviewer sign off on the verified subset.

Quick validator (`src/validate_catalog.py`):

```python
from pathlib import Path
import pandas as pd

path = Path('data/raw/sri_lanka_fertilizer_recommendation_dataset.csv')
if not path.exists():
    raise FileNotFoundError(f'Obtain and validate the real dataset: {path}')

df = pd.read_csv(path)
required = {
    'crop_name', 'agro_ecological_zone', 'water_regime',
    'variety_lifespan', 'application_stage',
    'urea_kg_per_ha', 'tsp_kg_per_ha', 'mop_kg_per_ha',
    'source_institution', 'source_portal_url'
}
missing = required - set(df.columns)
assert not missing, f'Missing columns: {sorted(missing)}'

for c in ['urea_kg_per_ha', 'tsp_kg_per_ha', 'mop_kg_per_ha']:
    vals = pd.to_numeric(df[c], errors='coerce')
    assert not vals.isna().any(), f'Non-numeric or missing values in {c}'
    assert (vals >= 0).all(), f'Negative fertilizer amount in {c}'

assert df['source_portal_url'].astype(str).str.startswith('https://').all()
print('Basic structure OK; manual source audit still required.')
print('Rows:', len(df))
print(df.groupby(['crop_name', 'application_stage']).size().head(20))
```

**Catalog inconsistency to investigate:** The user-supplied description says `urea_bags_50kg_ha` is an *integer* equal to `ceil(dose/50)`; that's purchasing bags, not application quantity. Keep actual kg amounts separately and calculate purchased bag count *at the end*. Do not round all fertilizer recommendations up to whole bags for application.

---

## 6. Build the fertilizer reference engine **before AI**

`src/fertilizer_lookup.py` (minimal, conservative example):

```python
import math
import pandas as pd

FERT_COLS = [
    'urea_kg_per_ha', 'tsp_kg_per_ha', 'mop_kg_per_ha',
    'znso4_kg_per_ha'
]

def lookup_schedule(df: pd.DataFrame, *, crop: str, zone: str,
                    water_regime: str, lifespan: str,
                    hectares: float) -> list[dict]:
    if not (0 < hectares <= 10000):
        raise ValueError('Invalid cultivated area')
    match = df.loc[
        df['crop_name'].eq(crop)
        & df['agro_ecological_zone'].eq(zone)
        & df['water_regime'].eq(water_regime)
        & df['variety_lifespan'].eq(lifespan)
    ].copy()

    # In production: apply verified district/package filtering BEFORE accepting a match.
    if match.empty:
        raise LookupError('No audited fertilizer package available')
    if 'package_id' not in match or match['package_id'].nunique() != 1:
        raise LookupError('Ambiguous package: select district/source/version')

    stages = match.loc[
        ~match['application_stage'].str.lower().eq('total season')
    ].copy()
    if stages['application_stage'].duplicated().any():
        raise LookupError('Duplicate stages in selected package')

    result = []
    for _, r in stages.iterrows():
        amounts = {}
        for col in FERT_COLS:
            if col not in stages or pd.isna(r[col]):
                amounts[col.replace('_kg_per_ha', '_kg')] = None
            else:
                amounts[col.replace('_kg_per_ha', '_kg')] = (
                    round(float(r[col]) * hectares, 3)
                )
        result.append({
            'stage': r['application_stage'],
            'timing_days_after_establishment': (
                None if pd.isna(r.get('timing_days_after_establishment'))
                else int(r['timing_days_after_establishment'])
            ),
            'amounts': amounts,
            'source_url': r['source_portal_url']
        })
    return result

def purchase_bags(kg: float, bag_size_kg: float = 50) -> int:
    return math.ceil(kg / bag_size_kg)
```

**Before production:** implement source revision, district-specific scope matching, stage aliases, all relevant fertilizer materials, actual source-specific calendar offsets, and an **audited** `package_id`. Without those, the function deliberately rejects ambiguous recommendations. Convert acres to hectares using `hectares = acres / 2.47105`. Never add a total-season summary row to stage doses.

**Important exception example:** the official HORDI tomato page describes a different TSP package for Badulla district; therefore never match merely by crop name and ignore geography. See references.

---

## 7. Implement soil interpretation as a transparent rules module

Inputs should include `{test_method, pH, EC_dS_m, Olsen_P_mg_kg, NH4OAc_K_mg_kg, ...}` and lab date. Validate ranges and units.

Do **not** turn the 7 catalog soil chemistry parameters into an ML training set. Seven threshold records are *reference metadata*, not evidence of crop outcomes. Moreover, the quoted soil ranges are not automatically valid for every crop, ecology and testing method.

Implement `src/soil_rules.py` as a versioned set of conditions **approved by your agronomy reviewer**, each with:

```json
{
  "rule_id": "EXAMPLE_PH_REVIEW",
  "crop": "Paddy (Rice)",
  "test_method": "verified laboratory method",
  "condition": "pH outside reviewed crop-specific interval",
  "output": "Request soil specialist review before changing amendment rates",
  "source_url": "https://doa.gov.lk/...",
  "status": "DRAFT_NOT_APPROVED"
}
```

When a laboratory result is missing, display **"Soil test unavailable: no soil-specific fertilizer adjustment"**; never silently assume neutral soil or automatically prescribe dolomite/zinc from a generic claim.

---

## 8. PyTorch crop recommendation model (train only with defensible labels)

### 8.1 Define the ML problem correctly

**Goal:** rank eligible crops for a field under its conditions. First hard-filter crops using verified region, season, water availability and crop restrictions. Then use a PyTorch model to estimate *suitability* or expected favorable outcome for each remaining candidate.

**Minimum independent training dataset:** `data/processed/crop_outcomes.csv`, one row per **real crop-season/field observation** (or verified expert-rated scenario), not fertilizer application stage. Suggested fields:

```text
field_or_farm_id, season_id, date, district, agro_zone, season,
water_regime, crop_name, variety_lifespan, soil_ph, soil_ec,
soil_p, soil_k, temperature_mean, rainfall_total,
water_available, suitability_label, label_source
```

`label_source` should state whether suitability is an agronomist rating or an objectively defined outcome. Never claim an expert-scored label is observed yield. The catalog's 113 fertilizer rows and 22 season totals **do not contain this target**.

### 8.2 Split by farmer/field and time

- Keep all rows from the same field/season together; prevent leakage into test data.
- Prefer training on older seasons and testing on newer, unseen fields/areas.
- Do not standardize using the test set.
- Measure both overall and per-zone performance; inspect underrepresented districts.
- Preserve exact feature vocabulary and numeric scaler with checkpoint.

### 8.3 Starter model: PyTorch multilayer perceptron

This is a **starter baseline**, not a claim that a neural network is better than rules or tree models. For small tabular datasets, compare against a majority-class and a simple classical baseline.

`src/crop_model.py`:

```python
import torch
from torch import nn

class CropSuitabilityNet(nn.Module):
    def __init__(self, n_features: int):
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(n_features, 64),
            nn.ReLU(),
            nn.Dropout(0.2),
            nn.Linear(64, 32),
            nn.ReLU(),
            nn.Linear(32, 1)  # Binary logit: suitable vs not suitable
        )

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return self.net(x).squeeze(-1)
```

`src/train_crop.py` (complete minimal training loop; requires real labeled data):

```python
from pathlib import Path
import json
import numpy as np
import pandas as pd
import torch
from torch import nn
from torch.utils.data import TensorDataset, DataLoader
from sklearn.model_selection import GroupShuffleSplit
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.metrics import classification_report, roc_auc_score
import joblib

from crop_model import CropSuitabilityNet

DATA = Path('data/processed/crop_outcomes.csv')
OUT = Path('artifacts')
OUT.mkdir(exist_ok=True)
if not DATA.exists():
    raise FileNotFoundError('First collect real crop outcome labels: ' + str(DATA))

df = pd.read_csv(DATA)
CATS = ['district', 'agro_zone', 'season', 'water_regime', 'crop_name']
NUMS = [
    'soil_ph', 'soil_ec', 'soil_p', 'soil_k',
    'temperature_mean', 'rainfall_total', 'water_available'
]
required = CATS + NUMS + ['field_or_farm_id', 'suitability_label']
if df[required].isna().any().any():
    raise ValueError('Missing inputs: implement documented imputation or collect values')
if not set(df['suitability_label'].unique()).issubset({0, 1}):
    raise ValueError('Expected binary suitability_label values: 0, 1')
if df['field_or_farm_id'].nunique() < 5:
    raise ValueError('Too few independent farms for a credible split')

splitter = GroupShuffleSplit(n_splits=1, test_size=0.2, random_state=42)
train_idx, test_idx = next(splitter.split(df, groups=df['field_or_farm_id']))
train, test = df.iloc[train_idx], df.iloc[test_idx]
pre = ColumnTransformer([
    ('num', StandardScaler(), NUMS),
    ('cat', OneHotEncoder(handle_unknown='ignore', sparse_output=False), CATS)
], sparse_threshold=0)
X_train = pre.fit_transform(train[NUMS + CATS]).astype(np.float32)
X_test = pre.transform(test[NUMS + CATS]).astype(np.float32)
y_train = train['suitability_label'].to_numpy(dtype=np.float32)
y_test = test['suitability_label'].to_numpy(dtype=np.float32)

if len(set(y_train)) < 2 or len(set(y_test)) < 2:
    raise ValueError('Each split must include suitable and unsuitable samples')

torch.manual_seed(42)
model = CropSuitabilityNet(X_train.shape[1])
optimizer = torch.optim.AdamW(model.parameters(), lr=1e-3, weight_decay=1e-3)
loss_fn = nn.BCEWithLogitsLoss()
loader = DataLoader(TensorDataset(torch.from_numpy(X_train),
                                  torch.from_numpy(y_train)),
                    batch_size=32, shuffle=True)

for epoch in range(40):
    model.train()
    total_loss = 0.0
    for xb, yb in loader:
        optimizer.zero_grad()
        logits = model(xb)
        loss = loss_fn(logits, yb)
        loss.backward()
        optimizer.step()
        total_loss += loss.item() * len(xb)
    if (epoch + 1) % 10 == 0:
        print(f'epoch {epoch+1}: train loss {total_loss/len(train):.4f}')

model.eval()
with torch.no_grad():
    scores = torch.sigmoid(model(torch.from_numpy(X_test))).numpy()
print(classification_report(y_test.astype(int), (scores >= .5).astype(int),
                            zero_division=0))
print('Held-out ROC AUC:', roc_auc_score(y_test, scores))

torch.save(model.state_dict(), OUT / 'crop_suitability_state.pt')
joblib.dump(pre, OUT / 'crop_preprocessor.joblib')
(OUT / 'crop_model_meta.json').write_text(json.dumps({
    'num_features': int(X_train.shape[1]),
    'categorical_features': CATS,
    'numerical_features': NUMS,
    'decision_threshold': 0.5,
    'model_version': 'v0.1-research'
}, indent=2))
```

Run:

```bash
# Run from ai-service root
python src/train_crop.py
```

**Path note:** Run commands from the `ai-service` root. The training script imports `crop_model.py` from its sibling `src` directory automatically.

### 8.4 Ranking crops at inference

1. Validate region, season, crop candidate, and soil readings.
2. Retrieve the **verified eligible crops** for this location; reject unsupported crops.
3. Duplicate the request inputs into one candidate row per eligible crop.
4. Load the trusted saved preprocessing pipeline and PyTorch `state_dict`.
5. Transform the rows using the *fitted* preprocessing pipeline.
6. Convert logits to `torch.sigmoid(logits)` and sort by score.
7. Show **"model score"**, not proven yield or certainty. Flag unfamiliar zone/crop combinations and low coverage.
8. Only after the farmer chooses a crop should the fertilizer lookup choose an exact audited package.

Model loading pattern:

```python
import json
from pathlib import Path
import torch
import joblib
from crop_model import CropSuitabilityNet

base = Path('artifacts')
meta = json.loads((base / 'crop_model_meta.json').read_text())
preprocessor = joblib.load(base / 'crop_preprocessor.joblib')  # trusted file only
model = CropSuitabilityNet(meta['num_features'])
model.load_state_dict(torch.load(base / 'crop_suitability_state.pt',
                                 map_location='cpu', weights_only=True))
model.eval()
# rows = pandas DataFrame with EXACT trained feature columns.
# x = torch.tensor(preprocessor.transform(rows).astype('float32'))
# with torch.no_grad(): scores = torch.sigmoid(model(x)).tolist()
```

The illustrative MLP is binary suitability scoring, not a `CropClassifier` predicting a single crop label. That makes it possible to rank candidates without pretending one field has only one potentially suitable crop.

---

## 9. PyTorch irrigation and excess-water model (field hardware integration)

**Build this only after the basic field prototype and logging work.** For now, ESP32 must use deterministic emergency water-level cutoff and local timeouts.

### 9.1 Data collection

Record readings and actuator state every 1–5 minutes for experiments:

```text
timestamp,field_id,soil_moisture_pct,water_level_cm,
water_level_delta_cm_10min,rain_30min_mm,temp_c,
humidity_pct,flow_lpm,pump_on,drain_open,
future_irrigation_needed_60min,high_water_event_next_30min
```

The last two columns are **future observation labels** computed after the event window has elapsed, using an independently specified agronomic/engineering criterion. Don't simply train the model to replicate `pump_on` or `drain_open` flags; those are control actions rather than independent outcomes.

### 9.2 Feature model

Use the same MLP idea for a binary irrigation prediction on numerical features:

```python
import torch
from torch import nn

class FieldRiskNet(nn.Module):
    def __init__(self, n_features: int):
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(n_features, 32), nn.ReLU(),
            nn.Linear(32, 16), nn.ReLU(),
            nn.Linear(16, 1)
        )
    def forward(self, x):
        return self.net(x).squeeze(-1)
```

Train **two distinct targets** (`future_irrigation_needed_60min`, `high_water_event_next_30min`) with `BCEWithLogitsLoss`, retaining time-aware splits, sensor calibration and event class balance. Start with simple current/trend features; only consider GRU/LSTM time-series neural networks after acquiring multiple independent weather/irrigation events across days or seasons.

### 9.3 Local safety (mandatory)

Before issuing a motor command, the rule engine must confirm:

```text
if emergency_stop or sensor_invalid or controller_timed_out:
    pump OFF; drainage set to its engineered fail-safe state
elif water_level >= calibrated_high_limit:
    pump OFF; request drainage only if drainage path is safe
elif source_tank_empty or pump_runtime_exceeded:
    pump OFF
else:
    consider AI advisory + crop-specific calibrated irrigation policy
```

For field deployment, validate electrical, hydraulic and actuator fail-safe behavior. AI network outages must not defeat local safeguards.

---

## 10. Serve through FastAPI

Create `src/api.py` after training/validation. A starter API can provide:

```text
GET  /health
POST /api/v1/crops/rank
POST /api/v1/fertilizer/schedule
POST /api/v1/soil/interpret
POST /api/v1/field/predict-irrigation
POST /api/v1/field/predict-high-water
```

Request to `/api/v1/crops/rank`:

```json
{
  "district": "Kurunegala",
  "agro_zone": "VERIFIED_ZONE_CODE",
  "season": "Maha",
  "water_regime": "Irrigated",
  "area_acres": 1.5,
  "soil": {"ph": 6.0, "ec_ds_m": null},
  "candidates": ["Paddy (Rice)", "Tomato"]
}
```

Example **response shape** (values illustrative; do not serve unsupported numeric scores):

```json
{
  "model_version": "v0.1-research",
  "status": "INSUFFICIENT_VALIDATED_DATA",
  "recommendations": [],
  "message": "Crop suitability model not yet validated for these inputs",
  "warnings": ["Soil EC reading unavailable"],
  "review_required": true
}
```

Implement `FastAPI` with Pydantic validation, load model and preprocessors **once at startup**, use `torch.no_grad()` for inference, return a clear unsupported-coverage error rather than defaulting to a fake recommendation, and include `model_version`, `source_version`, and `prediction_timestamp` in responses.

Minimal runnable health endpoint:

```python
from fastapi import FastAPI
app = FastAPI(title='AgriShield Pre-Harvest AI')

@app.get('/health')
def health():
    return {'ok': True, 'service': 'preharvest-ai', 'version': 'v0.1'}
```

```bash
uvicorn src.api:app --reload --port 8000
# Open http://127.0.0.1:8000/docs
```

Spring Boot should authenticate users and devices, store requests/results in PostgreSQL, and call the Python API on the private network; React should only contact Spring Boot. For automated field control, the Spring Boot + local ESP32 safety logic decides whether and how to act. **Do not directly turn an AI score into a relay command.**

---

## 11. Database tables

```text
farms(id, user_id, district, ds_division, gnd_id, agro_zone_code,
      zone_mapping_source, area_hectares, water_regime)
soil_tests(id, farm_id, lab_name, test_date, method, units, values_json)
crop_observations(id, farm_id, season_id, crop_id, planting_date,
                  observed_outcome, label_source, created_at)
fertilizer_packages(id, crop_id, zone, water_regime, lifespan,
                    district_scope, version, source_url, review_status)
fertilizer_stages(id, package_id, stage, day_offset, urea_kg_ha,
                  tsp_kg_ha, mop_kg_ha, znso4_kg_ha, notes)
sensor_readings(id, device_id, observed_at, features_json, quality_flags)
model_predictions(id, farm_id, created_at, model_version, inputs_json,
                  predictions_json, warnings_json)
recommendation_audits(id, farm_id, reviewed_by, source_version,
                      decision, approved_at)
```

Enforce unique source/package keys; don't associate a farm with a GN/ASC automatically unless a validated location dataset explicitly supports the match.

---

## 12. Tests and evaluation

### Unit tests

- Reject `area_hectares <= 0`, negative fertilizer values, bad timestamps, and unknown zones.
- Confirm `1 hectare = approximately 2.47105 acres` conversion.
- Check all stage quantities sum to audited totals **per package**, without double-counting `Total Season`.
- Reject ambiguous district packages rather than choosing one at random.
- Check `None`/missing soil test values never trigger a precise adjustment.
- Verify an unavailable model responds `INSUFFICIENT_VALIDATED_DATA`.
- Simulate water-level critical conditions; pump must remain off even if AI says irrigate.

### ML evaluation

- Crop ranking: precision@k / recall@k where appropriate, binary F1, ROC-AUC, calibration, and per-zone coverage; compare against expert rules and simple baseline.
- Irrigation model: precision, recall, false irrigation, missed water stress, sensor failures, and water usage under matched experiments.
- High-water model: event recall, false alarms, lead time, and no compromise of fail-safe logic.
- Split by farm/season and time; do not mix adjacent sensor windows from one event across train/test.
- Report number of **independent farms, seasons and events**, not only number of sensor rows.
- Show uncertainty and **abstain** when the input region or conditions are unsupported.

### Acceptance criteria for a first live demonstration

- [ ] Farmer can select verified location/zone/water regime and farm extent.
- [ ] System retrieves a source-linked fertilizer calendar for at least **one fully audited package** (e.g., selected paddy regime).
- [ ] Soil input validation works; unknown parameters are labeled unknown.
- [ ] Sensor data is visible in the dashboard with timestamps.
- [ ] Local controller safely demonstrates pump stop and high-water behavior.
- [ ] Crop ranking is shown **only after** real outcome/expert-labeled training data and validation exist.
- [ ] All prediction screens distinguish **RULE-BASED**, **ML-PREDICTED**, and **NOT AVAILABLE**.

---

## 13. Practical eight-week development schedule

| Week | Deliverables | Evidence of completion |
|---|---|---|
| 1 | Acquire files, validate schema, create source register, choose one crop/regime | Data audit report and cited original source |
| 2 | Build verified package matcher and fertilizer calendar | Tests for stage sums, area scaling, district exception |
| 3 | Build farmer input API, soil validation and PostgreSQL tables | Working Postman/OpenAPI demo |
| 4 | Hook ESP32 field node to backend, collect soil/water/rain readings | Timestamped real sensor logs |
| 5 | Implement local threshold irrigation/drainage safety | Demonstrate safe pump/level reactions |
| 6 | Collect independent labels and train initial PyTorch model **if data suffices** | Holdout metrics or documented reason for abstention |
| 7 | Integrate model inference, dashboard and audit explanations | End-to-end tested workflows |
| 8 | Controlled demonstrations, safety tests, results, presentation | Comparison report and recorded demo |

If you have no legitimate crop-outcome labels by Week 6, **do not train a pretend crop recommender**. Deliver a strong, source-backed rule-based crop guide and the PyTorch training pipeline marked **research-ready**, and use the hardware-collected time series for the first real ML experiments when sufficient observations exist.

---

## 14. Exact build order / developer task checklist

1. [ ] Get the actual fertilizer, seasonal total and soil source files (not just Gemini's catalog description).
2. [ ] Save originals under `data/raw/` and record provenance/license/version.
3. [ ] Select **one** verified fertilizer package and location to implement first.
4. [ ] Add `package_id`, source date, district scope and audit status to verified data.
5. [ ] Build validation scripts and tests; reconcile stage rows and totals.
6. [ ] Implement exact fertilizer lookup and date/acre/50-kg-bag calculations.
7. [ ] Implement vetted soil-test interpretations and fallback for missing data.
8. [ ] Define farm/season/soil inputs and FastAPI contracts.
9. [ ] Add PostgreSQL schema and Spring Boot API integration.
10. [ ] Integrate ESP32 measurements, data quality flags, and local safety control.
11. [ ] Define crop suitability label *independently* of fertilizer lookup.
12. [ ] Collect representative labeled crop-season observations; assess whether sample size/coverage is adequate.
13. [ ] Train and evaluate PyTorch `CropSuitabilityNet`; compare with simple baseline.
14. [ ] Add model loading/inference and reject out-of-coverage requests.
15. [ ] Collect enough real field-water episodes; train PyTorch field prediction if justified.
16. [ ] Show source, reason, version, uncertainty, and rule-vs-ML status on every farmer recommendation.
17. [ ] Validate with Sri Lankan agricultural-domain reviewers before real-world farm use.

---

## 15. Verified reference pages and useful documentation

These official pages support the principle that recommendations depend on crop, regional regime and stage. They **do not verify** the user's claimed compiled CSV files or every threshold listed in that catalog.

- Sri Lanka Department of Agriculture / RRDI fertilizer recommendation index: https://doa.gov.lk/rrdi_fertilizerrecomendation/
- RRDI wet-zone irrigated paddy schedules: https://doa.gov.lk/rrdi_fertilizerrecomendation_irrigated_wz/
- RRDI intermediate/dry-zone irrigated paddy schedules: https://doa.gov.lk/rrdi_fertilizerrecomendation_irrigated_izdz/
- RRDI wet-zone rainfed paddy schedules: https://doa.gov.lk/rrdi_fertilizerrecomendation_rainfed_wz/
- RRDI intermediate/dry-zone rainfed paddy schedules: https://doa.gov.lk/rrdi_fertilizerrecomendation_rainfed_izdz/
- DOA HORDI tomato cultivation and fertilizer schedules (including Badulla exception): https://doa.gov.lk/hordi-crop-tomato/
- RRDI soil-test-based nutrient guidance (method/regime-specific example): https://doa.gov.lk/rrdi_fertilizerrecomendation_soilreport_rainfed_izdz/
- PyTorch installation: https://pytorch.org/get-started/locally/
- PyTorch tutorials: https://docs.pytorch.org/tutorials/
- FastAPI user guide: https://fastapi.tiangolo.com/tutorial/

**Final design rule:** AI may rank or forecast, but fertilizer amounts come from a *verified reference engine*; local field safety comes from *bounded deterministic controls*; every recommendation retains its provenance.
