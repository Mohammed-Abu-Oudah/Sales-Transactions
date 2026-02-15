from fastapi import FastAPI
from fastapi import HTTPException, status
from fastapi.encoders import jsonable_encoder
from pydantic import BaseModel
from processor import Processor
import json


class Item(BaseModel):
    product_id: str
    category: str
    price: float
    quantity: int

class Order(BaseModel):
    order_id: str
    customer_id: str
    order_date: str
    items: list[Item]
    payment_method: str

class Orders(BaseModel):
    orders: list[Order]



app = FastAPI(title="Sales Transactions API")

@app.get("/")
def home():
    return {"message" : "Here we go again!"}

@app.get("/HealthCheck")
def health_check():
    return {"message" : "Server is responding normally!"}

@app.post("/RawSales")
def raw_sales(sales_data: Orders):
    try:
        processor = Processor()
        validation_result = processor.validate_transactions(sales_data)
    except Exception as e:
        validation_result = False
    finally:
        if validation_result:
            export_data_to_json_file(sales_data, "data/raw_sales.json")
            return {"message" : "Transactions are valid and successfully exported to the raw_sales file"}
        else:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid transactions data.")
    


@app.get("/Clean_Normalize_Data")
def clean_normalize_data():
    try:
        with open("data/raw_sales.json", 'r') as f:
            raw_sales_data = json.load(f)
        processor = Processor()
        processor.clean_and_normalize_data(raw_sales_data)
    except Exception as e:
        return {"message" : "something went wrong during the cleaning of data"}
    
@app.get("/Summarize_Sales_Data")
def summarize_sales_data():
    try:
        with open('data/cleaned_sales.json', 'r') as f:
            cleaned_data = json.load(f)

        processor = Processor()
        processor.summarize_sales_data(cleaned_data)
        return {"message": "Sales data summarized successfully"}
    except Exception as e:
        return {"message": f"an error happened during data summary: {e}"}



def export_data_to_json_file(data, file_name):
    with open(file_name, 'w') as f:
        json.dump(jsonable_encoder(data), f)