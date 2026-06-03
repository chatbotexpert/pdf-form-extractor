import io
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pypdf import PdfReader

app = FastAPI(
    title="PDF Form Data Extractor API",
    description="API to extract interactive form field data from PDFs as JSON, designed for Power Automate and Vercel hosting.",
    version="1.0.0"
)

# Enable CORS to allow Power Automate or web hooks to access the API if needed
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def read_root():
    return {
        "status": "online",
        "service": "PDF Form Data Extractor API",
        "docs_url": "/docs"
    }

@app.get("/health")
def health_check():
    return {"status": "healthy"}

# The order matching the PDF form structure: Applicant, Leaseholder, Location, Proposed Dev, Invoice, Signature
FORM_FIELD_ORDER = [
    "Applicant Company",
    "Applicant Address",
    "Applicant Contact",
    "Applicant Phone",
    "Applicant Email",
    "Leaseholder Company",
    "Leaseholder Address",
    "Leaseholder Contact",
    "Leaseholder Phone",
    "Leaseholder Email",
    "Site Lot",
    "Site Address",
    "Devt Description",
    "Devt Reason",
    "Devt Current",
    "Devt Timing",
    "Devt Cost",
    "Invoice",
    "PO",
    "Date"
]

@app.post("/extract")
async def extract_pdf_data(file: UploadFile = File(...)):
    """
    Upload a fillable PDF form and retrieve the data in structured JSON format.
    """
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400, 
            detail="Invalid file format. Please upload a PDF file."
        )
        
    try:
        # Read file contents into memory
        file_bytes = await file.read()
        
        # Self-healing logic for common Power Automate / integration serialization issues:
        # Case 1: Received JSON wrapper like {"$content-type": "...", "$content": "base64..."}
        if file_bytes.strip().startswith(b"{"):
            try:
                import json
                import base64
                data_json = json.loads(file_bytes)
                if "$content" in data_json:
                    file_bytes = base64.b64decode(data_json["$content"])
            except Exception:
                pass
        
        # Case 2: Received raw base64 string (starts with 'JVBERi', the base64 for '%PDF')
        elif file_bytes.strip().startswith(b"JVBERi"):
            try:
                import base64
                file_bytes = base64.b64decode(file_bytes.strip())
            except Exception:
                pass
                
        # Load PDF using pypdf
        reader = PdfReader(io.BytesIO(file_bytes))
        fields = reader.get_fields()
        
        extracted = {}
        if fields:
            for name, field in fields.items():
                value = field.get("/V")
                
                # Clean up values
                if value is not None:
                    # pypdf returns NameObject for some fields like '/Yes' or '/Off'
                    val_str = str(value)
                    if val_str.startswith("/"):
                        val_str = val_str[1:]
                    
                    # Convert common PDF boolean states
                    if val_str.lower() in ("yes", "true"):
                        extracted[name] = True
                    elif val_str.lower() in ("off", "false"):
                        extracted[name] = False
                    else:
                        extracted[name] = val_str
                else:
                    extracted[name] = None
        
        # Order the fields according to the form layout
        ordered_extracted = {}
        for key in FORM_FIELD_ORDER:
            if key in extracted:
                ordered_extracted[key] = extracted[key]
                
        # Append any other fields that were not in the predefined list
        for key, val in extracted.items():
            if key not in ordered_extracted:
                ordered_extracted[key] = val
        
        return {
            "success": True,
            "filename": file.filename,
            "fields_extracted": len(ordered_extracted),
            "data": ordered_extracted
        }
    except Exception as e:
        # Sample the start of file_bytes to aid troubleshooting
        sample = ""
        try:
            sample = file_bytes[:100].decode("utf-8", errors="replace")
        except Exception:
            sample = str(file_bytes[:100])
        raise HTTPException(
            status_code=500, 
            detail=f"An error occurred while parsing the PDF: {str(e)}. Data sample received: {sample}"
        )
