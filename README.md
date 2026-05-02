# Finance Process Automation Agent

## Project overview
This repository is a portfolio demo of a finance operations AI agent that reviews monthly company spend, compares actuals against budget, detects review-worthy anomalies, and produces a finance-ready narrative summary with follow-up actions.

## Quickstart
### One-command demo
```bash
make demo
```

or

```bash
./run_demo.sh
```

### Validation only
```bash
make validate
```

These commands:
- run the deterministic finance analysis script
- run the unit tests
- regenerate `outputs/analysis_result.json`
- regenerate `outputs/analysis_result.md`

The demo is built around a synthetic April 2026 dataset for **BrnoTech Services s.r.o.** and is designed to showcase practical AI orchestration for finance operations rather than speculative autonomous accounting.

> This repository uses synthetic demonstration data only. It is not accounting, tax, audit, or legal advice.

## Local Web Demo
Run the FastAPI backend locally to test the upload workflow:

```bash
uvicorn app.main:app --reload
```

Then open `http://127.0.0.1:8000` and upload:
- expenses CSV
- budget CSV
- invoices JSON

The backend computes validated totals, category rollups, and anomaly flags deterministically, then returns a copyable `analysis_result.json` payload that can be pasted into Google Agent Studio as the source of truth. Anomaly lists are grouped under the `anomalies` object in the JSON output.

### Demo screenshots
The screenshots below show the local backend output and the Agent Studio workflow used for the final finance report.

| Backend totals | Category rollup |
| --- | --- |
| ![Backend upload totals](screenshots/backend_upload_result.jpg) | ![Backend category totals](screenshots/backend_category_totals.jpg) |

| Agent Studio prompt preview | Final finance report |
| --- | --- |
| ![Agent Studio prompt preview](screenshots/agent_studio_prompt_preview.jpg) | ![Agent Studio final report](screenshots/agent_studio_final_report.jpg) |

![Agent canvas](screenshots/agent_canvas.jpg)

## Business problem
Small and mid-sized companies often close the month with fragmented finance inputs:
- card expenses and bank transfers in one ledger
- invoices stored separately
- budgets tracked in spreadsheets
- manual review needed for duplicates, missing invoice references, and miscodings

That creates slow month-end review, inconsistent documentation, and avoidable finance cleanup work.

## Solution
The Finance Process Automation Agent ingests a monthly expense export, a budget file, and a structured invoice subset, then:
- summarizes total spend and budget variance
- aggregates category-level spend
- detects likely duplicate charges
- identifies missing invoice numbers
- highlights suspicious or policy-sensitive expenses
- spots likely miscategorization
- drafts a review-ready report and accountant follow-up email

The system is intentionally conservative: it flags issues for human review instead of making accounting decisions automatically.

## Agent workflow
1. Intake CSV and JSON finance inputs
2. Normalize transactions and invoice references
3. Aggregate spend by category
4. Compare actuals vs monthly budget
5. Detect review cases using heuristic rules
6. Generate a finance summary report
7. Draft an accountant follow-up email for unresolved items

See also:
- `docs/agent_design.md`
- `docs/workflow.md`
- `docs/test_cases.md`
- `docs/limitations.md`
- `docs/tool_design.md`

## Repo structure
```text
finance-ops-ai-agent/
├── README.md
├── data/
│   ├── expenses_april_2026.csv
│   ├── invoices_april_2026.json
│   └── budget_april_2026.csv
├── outputs/
│   ├── expected_agent_output.md
│   └── actual_agent_output.md
├── docs/
│   ├── agent_design.md
│   ├── workflow.md
│   ├── test_cases.md
│   └── limitations.md
├── screenshots/
│   └── .gitkeep
└── prompts/
    ├── system_instructions.md
    ├── data_generation_prompt.md
    └── test_prompt.md
```

## Demo dataset summary
The demo dataset contains:
- **60 expense rows** in `expenses_april_2026.csv`
- **9 budget categories** totaling **180,000 CZK** in `budget_april_2026.csv`
- **10 structured invoice records** in `invoices_april_2026.json`
- **1 expected narrative output** in `outputs/expected_agent_output.md`

April 2026 raw totals:
- total spend: **227,870 CZK**
- total budget: **180,000 CZK**
- variance: **+47,870 CZK (+26.6%)**

### Important note on invoice coverage
`invoices_april_2026.json` is a **sample subset for structured invoice enrichment**, not a full invoice mirror of every expense row. That is intentional for the demo and should not be interpreted as complete invoice coverage.

## Embedded anomaly cases
The dataset intentionally includes **6 review cases** across multiple issue types:
1. likely duplicate marketing charge: DigiAds Morava s.r.o.
2. likely duplicate travel charge: BrnoTaxi a.s.
3. missing invoice number: Bistro Centrum Brno
4. missing invoice number: RideGo CZ s.r.o.
5. suspicious/personal-looking Saturday dinner: Vinarna U Tri Lvu
6. miscategorized software license booked to office: OfficeSolutions CZ s.r.o.
7. large capex-like hardware purchase requiring review: TechShop Brno s.r.o.

You can describe this either as **6 review cases** or **7–9 flagged rows across 6 issue types**, depending on whether you count duplicate pairs as cases or rows.

## Sample expected output
The expected report demonstrates:
- executive summary with month-level variance
- category totals vs budget
- duplicate detection logic
- large outlier purchase detection
- suspicious discretionary spend review
- missing invoice reference handling
- category reclassification recommendation
- draft accountant email

See: `outputs/expected_agent_output.md`

## Why a deterministic validation layer is used
The LLM in Google Agent Studio should not perform source-of-record arithmetic for this project. Instead, a deterministic Python tool computes and validates all critical totals before any narrative is generated.

The LLM should **not manually calculate finance totals** for this demo. It should consume validated structured outputs produced by deterministic code.

This validation layer:
- reads the raw CSV/JSON finance inputs directly
- computes totals and category rollups deterministically
- validates fixed expected control values
- writes structured outputs to `outputs/analysis_result.json`
- writes a readable summary to `outputs/analysis_result.md`
- gives the LLM a trusted structured source instead of relying on freeform arithmetic

Recommended flow:
1. run `make demo` or `./run_demo.sh`
2. confirm validation passes
3. use `outputs/analysis_result.json` as the source of truth
4. let the LLM generate narrative only after structured calculations are complete

This makes the repo stronger as a finance portfolio piece because it shows that calculations are handled by code, while the LLM is limited to explanation and reporting.

## How to reproduce the demo
### Option 1: Google Agent Studio Preview
1. Open your Finance Process Automation Agent in Google Agent Studio.
2. Load or paste the system instructions from `prompts/system_instructions.md`.
3. Run `make demo` or `./run_demo.sh` locally first.
4. Open `outputs/analysis_result.json`.
5. Paste or provide the structured contents to the agent as the validated finance input.
6. Instruct the agent to use `analysis_result.json` as source of truth and not recalculate totals manually.
7. Run a monthly finance analysis prompt similar to `prompts/test_prompt.md`.
8. Compare the generated output with `outputs/expected_agent_output.md`.
9. Save the real run result into `outputs/actual_agent_output.md`.

### Option 2: Manual prompt testing
1. Run `make validate`.
2. Review `outputs/analysis_result.json` and `outputs/analysis_result.md`.
3. Paste a subset of the CSV into your test environment if needed for qualitative context.
4. Ask the agent for:
   - total monthly spend
   - budget variance by category
   - anomalies requiring review
   - accountant follow-up summary
5. Instruct the agent to use `analysis_result.json` as source of truth.
6. Validate the output against `docs/test_cases.md`.

## How to run validation
### Validate calculations and tests
```bash
make validate
```

This runs:
```bash
python3 scripts/analyze_finance_data.py
python3 -m unittest tests.test_analysis
```

### Run the full demo helper
```bash
make demo
```

or

```bash
./run_demo.sh
```

The demo helper prints:
- validation passed
- path to `outputs/analysis_result.json`
- path to `outputs/analysis_result.md`
- reminder to paste `analysis_result.json` into Google Agent Studio Preview

## How to use outputs/analysis_result.json in Google Agent Studio
Use `outputs/analysis_result.json` as the deterministic structured finance layer.

Recommended usage:
1. run `make demo`
2. open `outputs/analysis_result.json`
3. provide its contents to the agent
4. tell the agent explicitly:
   - use this JSON as source of truth
   - do not recalculate totals manually
   - generate narrative, recommendations, and email draft from the validated structure
5. treat `outputs/actual_agent_output.md` as the polished Agent Studio-style narrative generated from validated JSON, not from raw LLM arithmetic

This keeps arithmetic in deterministic code and limits the LLM to explanation and reporting.

## Limitations
- synthetic demo data, not real company records
- heuristic anomaly detection, not deterministic controls testing
- partial invoice JSON coverage by design
- no ERP, accounting software, or banking integration
- no automated journal entries or accounting postings
- no accounting, tax, or VAT advice
- human validation still required before action

More detail: `docs/limitations.md`

## Future improvements
- connect to ERP / accounting API
- add OCR-driven invoice extraction and reference reconciliation
- improve duplicate detection using fuzzy matching and payment metadata
- support approval workflows and audit trails
- generate machine-readable exception outputs alongside narrative reports
- add benchmark thresholds by category and vendor history

## CV bullet
**Built a finance operations AI agent demo that analyzed monthly spend, compared expenses to budget, detected anomaly cases (duplicates, missing invoices, miscategorizations, suspicious expenses), and generated review-ready finance reports plus accountant follow-up drafts.**
