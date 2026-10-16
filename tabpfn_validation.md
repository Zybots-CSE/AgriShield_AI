# Validation record — 2026-10-16

Branch: `feature/tabpfn-crop-scoring`.

## Passed

- Six unittest tests, including real Random Forest execution and JSON report checks.
- Dataset: 2,200 rows, seven numeric features, 22 classes; no duplicate feature vectors.
- Python source compilation and benchmark CLI help.
- Random Forest smoke benchmark: 176 training rows and 44 held-out rows, all 22 classes.
  Accuracy 0.977273; macro-F1 0.975758; top-three accuracy 1.0; log loss 0.307195.

## Not verified

Actual TabPFN inference was attempted twice. Dependencies installed successfully,
but the Hugging Face V2 checkpoint download stalled with a zero-byte incomplete file.
The second attempt disabled Xet and set HTTP timeouts; no TabPFN predictions were
produced. This is an external model-download blocker, not a passing inference test.
The stalled test processes were stopped rather than left running in the background.
The full 2,200-row comparison has not been run.

## Environment

Standard Windows CPython 3.14 was available; the PATH Python was an MSYS build with
no ML dependencies. A separate ignored `.venv-tabpfn` environment was created.
Direct packages: TabPFN 8.5.0, tabpfn-extensions 0.6.3, scikit-learn 1.9.1,
NumPy 2.5.4; PyTorch 2.14.1. See `requirements-tabpfn-lock.txt` for the resolved environment.

## Next check

Follow `tabpfn_implementation_plan.md` to run the TabPFN smoke command after checkpoint
access is working, then the full comparison. Require `run_status: completed` and a
`tabpfn` result before claiming model validation. Smoke accuracy on this CSV is not
evidence of Sri Lankan field performance.
