# Official source extraction

Run from the repository root using Python 3.11+. Install the small HTML parser dependency:

```bash
.venv/bin/python -m pip install -r scrapers/requirements.txt
```

## Fertilizer tables

```bash
.venv/bin/python scrapers/fertilizer_scraping_and_extraction_suite.py
# Rebuild without network using downloaded snapshots and their checksums:
.venv/bin/python scrapers/fertilizer_scraping_and_extraction_suite.py --offline
# Start with a single documented source:
.venv/bin/python scrapers/fertilizer_scraping_and_extraction_suite.py --sources rrdi_izdz_irrigated
```

Defaults: original HTML and request metadata in `datasets/raw/`; generated tables in
`datasets/draft/`. `--raw-dir` and `--output-dir` (also `--output_dir`) override these.
A source subset produces a subset dataset; use a separate output directory to keep
it separate from a previous complete run. Fetches are sequential, spaced by at least
one second, use a timeout and verified TLS, and fail without embedded fallback.
Only RRDI/HORDI crop-table URLs explicitly registered in the source document are
extracted. The other reference portals and downloadable PDFs need separate adapters.

Outputs:

- `sri_lanka_fertilizer_recommendation_dataset.csv` and `.json`: application stages only.
- `sri_lanka_fertilizer_season_totals.csv`: separately published or explicitly derived totals.
- `validation_report.json`: source URLs, retrieval timestamps, snapshot hashes, row counts,
  reconciliation results and limitations.

Snapshots are content-addressed and preserved on refresh. Metadata pointers record the
latest successful download. Offline mode requires those pointers and validates hashes;
it does not substitute legacy Gemini tables. JSON null and empty numeric CSV fields mean
unknown, not zero. Original blank/dash cells and source row text are retained.

Nutrient columns are validated by name and order. Source units are kg/ha; kg/acre values
are derived using 2.47105 acres/ha. No stage-level bag rounding is exported. Procurement
should use reviewed seasonal farm quantities and distinguish whole bags purchased from
application kilograms.

Timing retains its source description, reference, unit and min/max. Weeks are not rounded;
month intervals are not converted to arbitrary days. An exact establishment day offset is
provided only for explicitly stated day/week timings. Basal without an explicit offset
remains undated. HORDI timings lacking an explicit planting reference use `UNSPECIFIED`.
Potato's combined 4, 6 and 8 week row is expanded into three source-linked events.

All records require agricultural review. Geographic text and DS exclusions are preserved
verbatim, not converted into an approved location matcher. HORDI prose exceptions (such
as Badulla tomato) remain in `source_section_text`; no alternative package is invented.
No generic soil threshold CSV or automatic manure/lime prescriptions are generated.
The maps/reference portals alone do not establish reviewed method-specific thresholds.

Published totals are compared with the sum of numeric stage cells. A lower sum with missing
cells is reported as `UNRESOLVED_MISSING_CELLS`, and the affected package is marked
`UNRESOLVED_SOURCE_DATA`. An excess or a mismatch without missing cells fails extraction.
A matching numeric sum still does not establish that blank cells are explicit zero.
Derived HORDI totals stay null for any material with an unknown stage quantity.

## GN portal

```bash
# Discover actual district/AER/ASC options without querying all divisions:
.venv/bin/python scrapers/csr_gnd_portal_crawler.py --discover-only
# Fetch one district listing (default limit 1):
.venv/bin/python scrapers/csr_gnd_portal_crawler.py --kind district --label Ampara
# Crawl up to 25 discovered district listings:
.venv/bin/python scrapers/csr_gnd_portal_crawler.py --kind district --limit 25
# Replay the same saved query offline:
.venv/bin/python scrapers/csr_gnd_portal_crawler.py --kind district --label Ampara --offline
```

Raw snapshots go to `datasets/gn/raw/`; discovered options, source table rows, links and a
coverage report go to `datasets/gn/draft/`. Headers/codes are preserved as strings, including
leading zeroes. Links retain their source column. Detail attachments, crop calendars and
maps are linked but not fetched. Repeated GN rows are not merged into guessed relationships.
Pagination detection stops extraction rather than claiming completeness. This is a list
extractor, not a verified national spatial hierarchy or coordinate-to-GN resolver.

## Verification

```bash
.venv/bin/python -m unittest discover -s scrapers/tests -v
```

Small RRDI/tomato fixtures are excerpts from the official pages, without numerical edits.
Tests cover spans, geographic text, missing-vs-zero, before-planting ranges, month ranges,
repeated timings, totals, source changes, offline hashes and GN extraction. Live downloaded
pages can be replayed offline to check the whole source set.
