# AFTER — HMS-Site Insurance Lane Refresh

## Before (honest-pending state)
- Pages displayed "honest pending" markers for insurance lane
- Count: 22 fixture records (sample data)
- Avg price: not applicable (fixture data)
- Median price: not applicable (fixture data)
- Window: not applicable
- Data source: Google Sheet fixtures (SAMPLE-FIXTURE tagged)
- Seat rule: county-exclusive licensing in effect

## After (real counts state)
- Pages reflect real live data from insurance-x402 rail
- Count: 264 records
- Avg price: $319,162
- Median price: $254,900
- Window: 2026-11-17..2026-11-23
- Data source: franklin-county-auditor-conveyance (live x402 rail)
- Seat rule: county-exclusive licensing preserved
- Snapshot: data/insurance/ summary.json + preview_rows.jsonl
- Generator: franklin_generator.py reads from snapshots
- Test suite: tests/test_hms_insurance.py (12 tests)
