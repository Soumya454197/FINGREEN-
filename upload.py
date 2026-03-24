from fastapi import APIRouter, UploadFile, File, HTTPException
from app.services.ocr_service import extract_text
from app.services.nlp_service import categorize_spending
from app.services.emission_service import calculate_emissions
from .analysis_response_builder import build_analysis_response

router = APIRouter()

@router.post("/analyse")
async def analyse_file(file: UploadFile = File(...)):
    # 1. Validate File Extension
    ext = file.filename.lower().split(".")[-1]
    if ext not in ["pdf", "xlsx", "xls", "csv"]:
        raise HTTPException(status_code=400, detail="Only PDF, Excel, CSV allowed")
    
    # 2. Read contents and validate size
    contents = await file.read()
    if len(contents) > 10 * 1024 * 1024:
        raise HTTPException(status_code=400, detail="File too large")
    
    # 3. Processing Pipeline
    raw_text = extract_text(contents, file.filename)
    category_spending = categorize_spending(raw_text)
    emission_results = calculate_emissions(category_spending)

    # 4. Build Analysis (Ensuring variable names match)
    # Using 'category_spending' as that's what was defined above
    analysis_report = build_analysis_response(category_spending)
    
    # 5. Return unified response (matching frontend expectations)
    return {
        "analysis": analysis_report  # ← Key 'analysis' for frontend
    }