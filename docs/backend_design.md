# Backend Design

## Purpose
The FastAPI backend gives the demo a local upload workflow for the same deterministic finance analysis used by the command-line validation script.

Users upload:
- expenses CSV
- budget CSV
- invoices JSON

The backend parses those files, runs deterministic totals and anomaly detection, and returns both an HTML result page and a JSON API response.

## Routes
- `GET /` renders the upload form.
- `POST /analyze` accepts uploaded files and renders the analysis result in HTML.
- `POST /api/analyze` accepts uploaded files and returns the analysis result as JSON.

## Analysis Result Schema
The upload backend returns one analysis object with validated totals, category rollups, budget variance, and grouped anomaly structures.

Top-level sections include:
- `metadata`
- `validation`
- `budget`
- `totals`
- `category_totals_czk`
- `budget_variance`
- `anomalies`
- `invoice_records_count`
- `expense_rows_count`

Anomaly arrays are available only under `anomalies`:
- `anomalies.duplicate_candidates`
- `anomalies.missing_invoice_rows`
- `anomalies.suspicious_transactions`
- `anomalies.miscategorized_candidates`

The backend does not also emit those four anomaly arrays as top-level fields. This keeps the JSON payload compact and gives Agent Studio one stable location for review flags.
