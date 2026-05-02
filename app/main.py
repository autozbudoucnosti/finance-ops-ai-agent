from __future__ import annotations

import json
from pathlib import Path
from typing import Annotated

from fastapi import FastAPI, File, HTTPException, Request, UploadFile
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from app.finance_analyzer import FinanceInputError, analyze_finance_uploads

APP_DIR = Path(__file__).resolve().parent

app = FastAPI(title="Finance Ops AI Agent Backend")
app.mount("/static", StaticFiles(directory=APP_DIR / "static"), name="static")
templates = Jinja2Templates(directory=APP_DIR / "templates")

async def _analyze_upload_files(expenses_file: UploadFile, budget_file: UploadFile, invoices_file: UploadFile) -> dict:
    expenses_content = await expenses_file.read()
    budget_content = await budget_file.read()
    invoices_content = await invoices_file.read()
    return analyze_finance_uploads(expenses_content, budget_content, invoices_content, expenses_filename=expenses_file.filename or "expenses.csv", budget_filename=budget_file.filename or "budget.csv", invoices_filename=invoices_file.filename or "invoices.json")

@app.get("/", response_class=HTMLResponse)
async def index(request: Request) -> HTMLResponse:
    return templates.TemplateResponse(request, "index.html", {"analysis": None, "analysis_json": "", "error": None})

@app.post("/analyze", response_class=HTMLResponse)
async def analyze_page(request: Request, expenses_file: Annotated[UploadFile, File(...)], budget_file: Annotated[UploadFile, File(...)], invoices_file: Annotated[UploadFile, File(...)]) -> HTMLResponse:
    try:
        analysis = await _analyze_upload_files(expenses_file, budget_file, invoices_file)
    except FinanceInputError as exc:
        return templates.TemplateResponse(request, "index.html", {"analysis": None, "analysis_json": "", "error": str(exc)}, status_code=400)
    return templates.TemplateResponse(request, "index.html", {"analysis": analysis, "analysis_json": json.dumps(analysis, ensure_ascii=False, indent=2), "error": None})

@app.post("/api/analyze")
async def analyze_api(expenses_file: Annotated[UploadFile, File(...)], budget_file: Annotated[UploadFile, File(...)], invoices_file: Annotated[UploadFile, File(...)]) -> JSONResponse:
    try:
        analysis = await _analyze_upload_files(expenses_file, budget_file, invoices_file)
    except FinanceInputError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return JSONResponse(analysis)
