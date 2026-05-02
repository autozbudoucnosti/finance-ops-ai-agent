import unittest
from pathlib import Path

from fastapi.testclient import TestClient

from app.finance_analyzer import analyze_finance_uploads
from app.main import app

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"

def read_fixture(name: str) -> bytes:
    return (DATA_DIR / name).read_bytes()

class TestBackendFinanceAnalysis(unittest.TestCase):
    def setUp(self):
        self.expenses = read_fixture("expenses_april_2026.csv")
        self.budget = read_fixture("budget_april_2026.csv")
        self.invoices = read_fixture("invoices_april_2026.json")

    def test_index_renders_upload_form(self):
        client = TestClient(app)
        response = client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertIn("Finance Ops AI Agent Backend", response.text)
        self.assertIn('name="expenses_file"', response.text)

    def test_upload_adapter_returns_expected_analysis(self):
        analysis = analyze_finance_uploads(self.expenses, self.budget, self.invoices, expenses_filename="expenses_april_2026.csv", budget_filename="budget_april_2026.csv", invoices_filename="invoices_april_2026.json")
        self.assertEqual(analysis["validation"]["expense_row_count"], 60)
        self.assertEqual(analysis["totals"]["raw_spend_czk"], 227870)
        self.assertEqual(analysis["budget"]["total_czk"], 180000)
        self.assertEqual(analysis["totals"]["duplicate_reversal_czk"], 4580)
        self.assertEqual(analysis["totals"]["corrected_after_duplicates_czk"], 223290)
        self.assertEqual(analysis["totals"]["corrected_after_duplicates_and_vinarna_exclusion_czk"], 218490)
        self.assertEqual(analysis["category_totals_czk"]["hardware"], 78500)
        self.assertEqual(len(analysis["anomalies"]["duplicate_candidates"]), 2)
        self.assertEqual(len(analysis["anomalies"]["missing_invoice_rows"]), 2)
        self.assertEqual(len(analysis["anomalies"]["suspicious_transactions"]), 2)
        self.assertEqual(len(analysis["anomalies"]["miscategorized_candidates"]), 1)
        self.assertNotIn("duplicate_candidates", analysis)
        self.assertNotIn("missing_invoice_rows", analysis)
        self.assertNotIn("suspicious_transactions", analysis)
        self.assertNotIn("miscategorized_candidates", analysis)

    def test_api_analyze_accepts_file_uploads(self):
        client = TestClient(app)
        response = client.post("/api/analyze", files={"expenses_file": ("expenses_april_2026.csv", self.expenses, "text/csv"), "budget_file": ("budget_april_2026.csv", self.budget, "text/csv"), "invoices_file": ("invoices_april_2026.json", self.invoices, "application/json")})
        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertEqual(payload["validation"]["expense_row_count"], 60)
        self.assertEqual(payload["totals"]["raw_spend_czk"], 227870)
        self.assertIn("anomalies", payload)
        self.assertNotIn("duplicate_candidates", payload)

    def test_html_analyze_renders_summary_and_copyable_json(self):
        client = TestClient(app)
        response = client.post("/analyze", files={"expenses_file": ("expenses_april_2026.csv", self.expenses, "text/csv"), "budget_file": ("budget_april_2026.csv", self.budget, "text/csv"), "invoices_file": ("invoices_april_2026.json", self.invoices, "application/json")})
        self.assertEqual(response.status_code, 200)
        self.assertIn("Row count", response.text)
        self.assertIn("227,870 CZK", response.text)
        self.assertIn("Copyable JSON Output", response.text)
        self.assertIn("raw_spend_czk", response.text)

    def test_api_analyze_rejects_invalid_json(self):
        client = TestClient(app)
        response = client.post("/api/analyze", files={"expenses_file": ("expenses_april_2026.csv", self.expenses, "text/csv"), "budget_file": ("budget_april_2026.csv", self.budget, "text/csv"), "invoices_file": ("invoices_april_2026.json", b"{bad", "application/json")})
        self.assertEqual(response.status_code, 400)
        self.assertIn("not valid JSON", response.json()["detail"])

if __name__ == "__main__":
    unittest.main()
