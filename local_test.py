import json
import sys
from pypdf import PdfReader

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

def extract_pdf_form_data(pdf_path):
    """
    Extracts form fields and their values from a fillable PDF.
    """
    try:
        reader = PdfReader(pdf_path)
        fields = reader.get_fields()
        
        extracted = {}
        if not fields:
            return extracted
            
        for name, field in fields.items():
            value = field.get("/V")
            
            # Clean up field values
            if value is not None:
                # pypdf returns NameObject for some fields like '/Yes' or '/Off' or radio selections.
                # Stringify and strip leading slash if present.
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
                
        return ordered_extracted
    except Exception as e:
        print(f"Error reading PDF: {e}", file=sys.stderr)
        return None

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python local_test.py <path_to_pdf>")
        sys.exit(1)
        
    pdf_file = sys.argv[1]
    data = extract_pdf_form_data(pdf_file)
    if data is not None:
        print(json.dumps(data, indent=2))
