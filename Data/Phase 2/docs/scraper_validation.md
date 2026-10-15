# Scraper validation — 15 October 2026

Replaced the Gemini hardcoded compiler with extraction from 11 official HTML pages listed
in `sri_lanka_fertilizer_sources_table.md`. Corrected Google search redirect targets in that
register. Superseded Gemini datasets and the chat transcript were removed after rebuilding the source-backed draft datasets.

## Observed output

- 83 application-stage records, 20 source-table/age-group packages.
- 11 RRDI packages and 9 HORDI packages across seven horticultural crops.
- 44 RRDI material-total comparisons (11 packages × 4 materials).
- One unresolved zinc allocation in wet-zone irrigated 3½-month rice. The source publishes
  5 kg/ha total but all application cells are blank. Preserved unknown; package flagged.
- Intermediate/dry-zone rainfed source contains only 3- and 3½-month schedules. No
  four-month schedule was synthesized from the Gemini catalog.
- Tomato Badulla exception is source prose and is retained for review, not synthesized
  into a second structured package. These differences explain the smaller package count.
- GN homepage exposes 25 district, 46 AER and 535 ASC query options in the retrieved page.
- One Ampara district query returned 422 source rows. This does not establish national
  completeness. Source attachment URLs are retained with their table column.

Evidence: `datasets/raw/`, `datasets/draft/validation_report.json`, and
`datasets/gn/draft/validation_report.json`. Saved HTML has SHA-256 hashes and request
metadata. These are draft source extractions, not reviewed agronomic recommendations.

## Validation performed

Nine regression tests pass; full 11-page fertilizer extraction and the Ampara query were
replayed from saved source HTML without network access. No legacy dosage fallback was used.
No general soil-threshold dataset was generated because the supplied source register does
not establish approved crop/method-specific threshold rows. HORDI derived totals retain
unknown values when stage quantities are undocumented.

Next review: geographic eligibility, blank/dash meaning, source effective dates and reuse
permissions, prose exceptions, and agronomist sign-off. The API must not treat these draft
packages as approved recommendations.
