Terminal 1 (User Service): uvicorn user_service:user_app --port 8001 --reload
Terminal 2 (Product Service): uvicorn product_service:product_app --port 8002 --reload
Terminal 3 (API Gateway): uvicorn gateway:gateway_app --port 8000 --reload





Open your browser or use curl.
Request User: curl http://localhost:8000/users/1
Expected Output: {"user_id":1,"username":"alice","email":"alice@example.com"}
Request Product: curl http://localhost:8000/products/abc
Expected Output: {"product_id":"abc","name":"Laptop","price":1200.00}
Create User: curl -X POST http://localhost:8000/users -H "Content-Type: application/json" -d '{"username": "bob", "email": "bob@example.com"}'
Expected Output: {"message":"User created successfully","user_id":101,"username":"bob","email":"bob@example.com"}
Invalid Request: curl http://localhost:8000/orders/123
Expected Output: {"detail":"Not Found"}