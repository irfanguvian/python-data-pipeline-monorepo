from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db, engine, Base
from models.customer import Customer
from services.ingestion import run_ingestion_pipeline

# Ensure tables are created
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Pipeline Service")


@app.post("/api/ingest")
def ingest_data():
    try:
        records = run_ingestion_pipeline()
        return {"status": "success", "records_processed": records}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/customers")
def list_customers(page: int = 1, limit: int = 10, db: Session = Depends(get_db)):
    skip = (page - 1) * limit
    customers = db.query(Customer).offset(skip).limit(limit).all()
    return customers


@app.get("/api/customers/{id}")
def get_customer(id: str, db: Session = Depends(get_db)):
    customer = db.query(Customer).filter(Customer.customer_id == id).first()
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")
    return customer
