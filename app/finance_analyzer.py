from __future__ import annotations

import csv
import io
import json
from dataclasses import asdict
from typing import Any

from scripts.analyze_finance_data import (
    SUSPICIOUS_VENDOR,
    ValidationResult,
    compute_budget_variance,
    compute_category_totals,
    find_duplicate_candidates,
    find_missing_invoice_rows,
    find_miscategorized_candidates,
    find_suspicious_transactions,
)


class FinanceInputError(ValueError):
    """Raised when uploaded finance files cannot be parsed or validated."""


def _decode_upload(content: bytes, filename: str) -> str:
    try:
        return content.decode("utf-8-sig")
    except UnicodeDecodeError as exc:
        raise FinanceInputError(f"{filename} must be UTF-8 encoded.") from exc


def _require_columns(rows: list[dict[str, Any]], required_columns: set[str], filename: str) -> None:
    if not rows:
        raise FinanceInputError(f"{filename} does not contain any data rows.")

    missing = required_columns - set(rows[0])
    if missing:
        missing_list = ", ".join(sorted(missing))
        raise FinanceInputError(f"{filename} is missing required columns: {missing_list}.")


def parse_expenses_csv(content: bytes, filename: str = "expenses.csv") -> list[dict[str, Any]]:
    text = _decode_upload(content, filename)
    rows = list(csv.DictReader(io.StringIO(text)))
    _require_columns(
        rows,
        {"date","vendor","invoice_number","description","category_hint","amount_czk","payment_method","employee","department","notes"},
        filename,
    )

    for index, row in enumerate(rows, start=2):
        try:
            row["amount_czk"] = int(row["amount_czk"])
        except (TypeError, ValueError) as exc:
            raise FinanceInputError(f"{filename} row {index} has an invalid amount_czk value.") from exc
        row["invoice_number"] = row.get("invoice_number") or ""
        row["notes"] = row.get("notes") or ""

    return rows


def parse_budget_csv(content: bytes, filename: str = "budget.csv") -> list[dict[str, Any]]:
    text = _decode_upload(content, filename)
    rows = list(csv.DictReader(io.StringIO(text)))
    _require_columns(rows, {"category", "monthly_budget_czk"}, filename)

    for index, row in enumerate(rows, start=2):
        try:
            row["monthly_budget_czk"] = int(row["monthly_budget_czk"])
        except (TypeError, ValueError) as exc:
            raise FinanceInputError(f"{filename} row {index} has an invalid monthly_budget_czk value.") from exc

    return rows


def parse_invoices_json(content: bytes, filename: str = "invoices.json") -> list[dict[str, Any]]:
    text = _decode_upload(content, filename)
    try:
        invoices = json.loads(text)
    except json.JSONDecodeError as exc:
        raise FinanceInputError(f"{filename} is not valid JSON.") from exc

    if not isinstance(invoices, list):
        raise FinanceInputError(f"{filename} must contain a JSON array of invoice records.")

    return invoices


def build_upload_validation(expenses: list[dict[str, Any]], budget_rows: list[dict[str, Any]], duplicate_candidates: list[dict[str, Any]]) -> ValidationResult:
    raw_total = sum(row["amount_czk"] for row in expenses)
    budget_total = sum(row["monthly_budget_czk"] for row in budget_rows)
    duplicate_reversal = sum(item["reversal_amount_czk"] for item in duplicate_candidates)
    corrected_total = raw_total - duplicate_reversal
    suspicious_exclusion = sum(row["amount_czk"] for row in expenses if row["vendor"] == SUSPICIOUS_VENDOR)

    return ValidationResult(
        expense_row_count=len(expenses),
        raw_total_czk=raw_total,
        budget_total_czk=budget_total,
        duplicate_reversal_czk=duplicate_reversal,
        corrected_total_after_duplicates_czk=corrected_total,
        corrected_total_after_duplicates_and_vinarna_exclusion_czk=corrected_total - suspicious_exclusion,
    )


def analyze_finance_uploads(expenses_content: bytes, budget_content: bytes, invoices_content: bytes, *, expenses_filename: str = "expenses.csv", budget_filename: str = "budget.csv", invoices_filename: str = "invoices.json") -> dict[str, Any]:
    expenses = parse_expenses_csv(expenses_content, expenses_filename)
    budget_rows = parse_budget_csv(budget_content, budget_filename)
    invoices = parse_invoices_json(invoices_content, invoices_filename)

    duplicate_candidates = find_duplicate_candidates(expenses)
    missing_invoice_rows = find_missing_invoice_rows(expenses)
    suspicious_transactions = find_suspicious_transactions(expenses)
    miscategorized_candidates = find_miscategorized_candidates(expenses)
    category_totals = compute_category_totals(expenses)
    budget_variance = compute_budget_variance(category_totals, budget_rows)
    validation = build_upload_validation(expenses, budget_rows, duplicate_candidates)
    budget_map = {row["category"]: row["monthly_budget_czk"] for row in budget_rows}

    return {
        "metadata": {"company": "Uploaded finance dataset", "currency": "CZK", "dataset_type": "uploaded", "source_files": {"expenses": expenses_filename, "budget": budget_filename, "invoices": invoices_filename}, "source_of_truth_policy": "These totals were calculated deterministically from uploaded files."},
        "validation": asdict(validation),
        "budget": {"by_category_czk": budget_map, "total_czk": validation.budget_total_czk},
        "totals": {"raw_spend_czk": validation.raw_total_czk, "duplicate_reversal_czk": validation.duplicate_reversal_czk, "corrected_after_duplicates_czk": validation.corrected_total_after_duplicates_czk, "corrected_after_duplicates_and_vinarna_exclusion_czk": validation.corrected_total_after_duplicates_and_vinarna_exclusion_czk, "overrun_vs_budget_czk": validation.raw_total_czk - validation.budget_total_czk, "overrun_vs_budget_pct": round(((validation.raw_total_czk - validation.budget_total_czk) / validation.budget_total_czk) * 100, 1) if validation.budget_total_czk else None},
        "category_totals_czk": category_totals,
        "budget_variance": budget_variance,
        "anomalies": {"duplicate_candidates": duplicate_candidates, "missing_invoice_rows": missing_invoice_rows, "suspicious_transactions": suspicious_transactions, "miscategorized_candidates": miscategorized_candidates},
        "invoice_records_count": len(invoices),
        "expense_rows_count": len(expenses),
    }
