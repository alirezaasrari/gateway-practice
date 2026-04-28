# This would be a separate Python application, possibly running on port 8002
from fastapi import FastAPI, HTTPException

product_app = FastAPI()

@product_app.get("/products/{product_id}")
async def get_product(product_id: str):
    # In a real app, this would query a database
    if product_id == "abc":
        return {"product_id": product_id, "name": "Laptop", "price": 1200.00}
    else:
        raise HTTPException(status_code=404, detail="Product not found")

@product_app.post("/products")
async def create_product(product_data: dict):
    # Simulate creating a product
    new_product_id = "xyz" # Some new ID
    return {"message": "Product created successfully", "product_id": new_product_id, **product_data}

# To run this: uvicorn product_service:product_app --port 8002 --reload
