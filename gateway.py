# gateway.py
from typing import Any, Dict

import httpx
from fastapi import FastAPI, Request
from starlette.responses import JSONResponse

# --- Configuration ---
# In a real gateway, these would be external (e.g., config file, K8s CRDs)
# We'll simulate backend services running on localhost with different ports.
BACKEND_SERVICES: Dict[str, Dict[str, Any]] = {
    "users": {"url": "http://localhost:8001", "routes": ["/users"]},
    "products": {"url": "http://localhost:8002", "routes": ["/products"]},
}

# --- Gateway Application ---
gateway_app = FastAPI()

# --- Middleware for Routing ---
# This middleware intercepts all requests and decides where to send them.
@gateway_app.middleware("http")
async def route_requests(request: Request, call_next):
    # Get the path from the incoming request
    path = request.url.path
    
    # Find the appropriate backend service based on the path prefix
    matched_service_key = None
    base_path_to_remove = ""

    for key, service_info in BACKEND_SERVICES.items():
        for route_prefix in service_info["routes"]:
            if path.startswith(route_prefix):
                matched_service_key = key
                base_path_to_remove = route_prefix
                break
        if matched_service_key:
            break

    if not matched_service_key:
        # If no service matches, return a 404
        return JSONResponse(status_code=404, content={"detail": "Not Found"})

    # Construct the target URL for the backend service
    backend_service = BACKEND_SERVICES[matched_service_key]
    backend_url = backend_service["url"]
    
    # Remove the matched prefix from the path to send the correct path to the backend
    # Example: if path is "/users/1" and prefix is "/users", send "/1" to backend
    target_path = path[len(base_path_to_remove):]
    if not target_path: # Handle root path case, e.g. /users/
        target_path = "/"

    # Forward the request to the backend service
    try:
        # Create a new httpx client for each request to manage connections properly
        # In a high-traffic gateway, you'd use a persistent client with connection pooling.
        async with httpx.AsyncClient(timeout=60.0) as client:
            # Get request details to forward
            method = request.method
            headers = dict(request.headers)
            # Remove 'host' header to prevent issues if backend expects its own host
            headers.pop('host', None) 
            
            # Forward the body if it exists
            body = await request.body() 
            
            # Make the request to the backend service
            backend_response = await client.request(
                method=method,
                url=f"{backend_url}{target_path}",
                headers=headers,
                content=body,
                params=request.query_params # Forward query parameters
            )

            # Construct the response from the backend service
            response_content = backend_response.content
            response_headers = backend_response.headers
            status_code = backend_response.status_code

            # Create a FastAPI JSONResponse from backend response
            # Note: This is a simplified way to handle responses. Real gateways might
            # need more sophisticated header/content manipulation.
            return JSONResponse(
                content=response_content.decode("utf-8"), # Decode content for JSONResponse
                status_code=status_code,
                headers=dict(response_headers)
            )
            
    except httpx.RequestError as exc:
        # Handle connection errors to the backend service
        print(f"An error occurred while requesting {exc.request.url!r}: {exc}")
        return JSONResponse(
            status_code=503, # Service Unavailable
            content={"detail": f"Backend service {matched_service_key} unavailable"}
        )
    except Exception as e:
        print(f"An unexpected error occurred: {e}")
        return JSONResponse(
            status_code=500,
            content={"detail": "An internal gateway error occurred"}
        )


# --- Health Check Endpoint ---
# This endpoint runs on the gateway itself, not forwarded.
@gateway_app.get("/gateway/health")
async def gateway_health():
    return {"status": "healthy", "gateway_running": True}

# You can also add endpoints here to check backend health if needed,
# but that would require making requests to backend health endpoints.
