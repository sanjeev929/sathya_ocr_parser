from fastapi import FastAPI, UploadFile, HTTPException, File, APIRouter, Request, Query,Form
from fastapi.responses import JSONResponse
from pydantic import BaseModel,ValidationError
from typing import List, Optional
import google.generativeai as genai
import tempfile
import shutil
from pathlib import Path
import fitz
from io import BytesIO
import os
from PIL import Image
import pytesseract
from pytesseract import Output
import qrcode
import base64
from io import BytesIO
from fastapi.responses import StreamingResponse
import imghdr
import json
import re
from typing import List, Dict
from google import genai
from pydantic import BaseModel
import pathlib
from pdf2image import convert_from_path


app = FastAPI()

class Item(BaseModel):
    description: str = None
    quantity: float = None
    unit_price: float = None
    subtotal: float = None

class Invoice_2(BaseModel):
    invoice_number: str = None 
    invoice_date: str = None 
    total_tax: float = None 
    invoice_amount: float = None 
    buyer_name: str = None 
    buyer_address: str = None 
    buyer_phone_number: str = None 
    seller_name: str = None 
    seller_address: str = None 
    seller_phone_number: str = None
    items: List[Item] = None

def extract_structured_data_json_for_parse_doc(key,file_path: str, model: BaseModel):
    # genai.configure(api_key="AIzaSyDzvxL-e_lGxUPo8O7MfOlkPq8RXMImPnQ")
    client = genai.Client(api_key=key)
    pdf_path = pathlib.Path(file_path)
    uploaded_file = client.files.upload(file=pdf_path)
    prompt = (
        f"Please extract structured data from the attached PDF file "
        f"and return the output strictly as JSON matching this schema: {model.schema_json()}"
    )
    result = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=[uploaded_file, prompt],
        config={"response_mime_type": "application/json"}
    )
    return result.text

class CheckDocs(BaseModel):
    account_number: str = None 
    account_nameholder: str = None 
    ifsc_code: str = None 

class Address(BaseModel):
    building:Optional[str] = None
    street:Optional[str] = None
    locality:Optional[str] = None
    city:Optional[str] = None
    district:Optional[str] = None
    state:Optional[str] = None
    pincode:Optional[str] = None  

class ExtractGst(BaseModel):
    legal_name:Optional[str] = None
    trade_name:Optional[str] = None
    gst_number:Optional[str] = None
    address_in_7_separate_feilds: Optional[Address] = None

class ExtractEnterprice(BaseModel):
    enterprise_type: Optional[str] = None
    register_number: Optional[str] = None
    major_activity: Optional[str] = None
    registration_of_enterprice: Optional[str] = None

class Extractpan(BaseModel):
 pan_no: Optional[str] = None 
 date_of_incorporation: Optional[str] = None

def extract_fields_gst(key, file_path: str, model: BaseModel):
    client = genai.Client(api_key=key)
    pdf_path = pathlib.Path(file_path)
    uploaded_file = client.files.upload(file=pdf_path)
    prompt = (
        f"Please extract structured data from the attached PDF file "
        f"and return the output strictly as JSON matching this schema: {model.schema_json()}"
    )
    result = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=[uploaded_file, prompt],
        config={"response_mime_type": "application/json"}
    )
    return result.text

def extract_fields_registration(key,file_path: str, model: BaseModel):
    client = genai.Client(api_key=key)
    pdf_path = pathlib.Path(file_path)
    uploaded_file = client.files.upload(file=pdf_path)
    prompt = (
        f"Please extract structured data from the attached PDF file "
        f"and return the output strictly as JSON matching this schema: {model.schema_json()}"
    )
    result = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=[uploaded_file, prompt],
        config={"response_mime_type": "application/json"}
    )
    return result.text

def extract_fields_pan_with_boxes(key,file_path: str, model: BaseModel):
    client = genai.Client(api_key=key)
    pdf_path = pathlib.Path(file_path)
    uploaded_file = client.files.upload(file=pdf_path)
    prompt = (
        f"Please extract structured data from the attached PDF file "
        f"and return the output strictly as JSON matching this schema: {model.schema_json()}"
    )
    result = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=[uploaded_file, prompt],
        config={"response_mime_type": "application/json"}
    )
    return result.text

@app.post("/parse_docs/")
async def parse_documents(request:Request,docs_category:int,key:Optional[str] = None,file: UploadFile = File(...)):
    """
    ## Document Categories:\n
    1 - cheque\n
    2 - GST\n
    3 - Registration Number\n
    4 - Pan No\n
    """
    if docs_category == 1:
        try:
            content_type = file.content_type
            extension = os.path.splitext(file.filename)[-1].lower()
            if "pdf" in content_type or extension == ".pdf":
                save_path = Path("mainfile.pdf")
            elif "image" in content_type or imghdr.what(file.file) is not None or extension in [".jpg", ".jpeg", ".png", ".bmp", ".tiff"]:
                file.file.seek(0)
                save_path = Path("mainimage." + extension.replace(".", "") if extension else "jpg")
            else:
                raise HTTPException(status_code=400, detail="Unsupported file type")
            with open(save_path, "wb") as f:
                shutil.copyfileobj(file.file, f)
            json_result = extract_structured_data_json_for_parse_doc(key, str(save_path), CheckDocs)
            json_result = json.loads(json_result)
            return json_result
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))
    elif docs_category == 2:
        try:
            content_type = file.content_type
            extension = os.path.splitext(file.filename)[-1].lower()
            if "pdf" in content_type or extension == ".pdf":
                save_path = Path("mainfile.pdf")
            elif "image" in content_type or imghdr.what(file.file) is not None or extension in [".jpg", ".jpeg", ".png", ".bmp", ".tiff"]:
                file.file.seek(0)
                save_path = Path("mainimage." + extension.replace(".", "") if extension else "jpg")
            else:
                raise HTTPException(status_code=400, detail="Unsupported file type")
            with open(save_path, "wb") as f:
                shutil.copyfileobj(file.file, f)
            json_result = extract_fields_gst(key, str(save_path), ExtractGst)
            json_result = json.loads(json_result)
            return json_result
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))
    elif docs_category == 3:
        try:
            content_type = file.content_type
            extension = os.path.splitext(file.filename)[-1].lower()
            if "pdf" in content_type or extension == ".pdf":
                save_path = Path("mainfile.pdf")
            elif "image" in content_type or imghdr.what(file.file) is not None or extension in [".jpg", ".jpeg", ".png", ".bmp", ".tiff"]:
                file.file.seek(0)
                save_path = Path("mainimage." + extension.replace(".", "") if extension else "jpg")
            else:
                raise HTTPException(status_code=400, detail="Unsupported file type")
            with open(save_path, "wb") as f:
                shutil.copyfileobj(file.file, f)
            json_result = extract_fields_registration(key, str(save_path), ExtractEnterprice)
            json_result = json.loads(json_result)
            return json_result
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))
    elif docs_category == 4:
        try:
            content_type = file.content_type
            extension = os.path.splitext(file.filename)[-1].lower()
            if "pdf" in content_type or extension == ".pdf":
                save_path = Path("mainfile.pdf")
            elif "image" in content_type or imghdr.what(file.file) is not None or extension in [".jpg", ".jpeg", ".png", ".bmp", ".tiff"]:
                file.file.seek(0)
                save_path = Path("mainimage." + extension.replace(".", "") if extension else "jpg")
            else:
                raise HTTPException(status_code=400, detail="Unsupported file type")
            with open(save_path, "wb") as f:
                shutil.copyfileobj(file.file, f)
            json_result = extract_fields_pan_with_boxes(key, str(save_path), Extractpan)
            json_result = json.loads(json_result)
            return json_result
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))