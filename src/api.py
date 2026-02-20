import os
import json
import shutil
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from src.extractor import TableExtractor


app = FastAPI(title="Intelligent Document Engine API")

# ✅ CORS (VERY IMPORTANT for React)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Development only
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEMP_UPLOAD_DIR = os.path.join(BASE_DIR, "src", "temp_uploads")
TEMP_OUTPUT_DIR = os.path.join(BASE_DIR, "src", "temp_output")

os.makedirs(TEMP_UPLOAD_DIR, exist_ok=True)
os.makedirs(TEMP_OUTPUT_DIR, exist_ok=True)


@app.post("/extract")
async def extract_table(file: UploadFile = File(...)):
    try:
        # Save uploaded file
        file_path = os.path.join(TEMP_UPLOAD_DIR, file.filename)

        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        # Extract tables
        extractor = TableExtractor(file_path, TEMP_OUTPUT_DIR)
        extractor.extract_tables()

        # Read generated JSON
        json_file_name = f"{os.path.splitext(file.filename)[0]}_tables.json"
        json_path = os.path.join(TEMP_OUTPUT_DIR, json_file_name)

        if not os.path.exists(json_path):
            raise HTTPException(status_code=404, detail="No tables extracted")

        with open(json_path, "r", encoding="utf-8") as f:
            tables_data = json.load(f)

        return {
            "success": True,
            "file_name": file.filename,
            "table_count": len(tables_data),
            "tables": tables_data
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
