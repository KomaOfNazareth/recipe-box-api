import httpx
import asyncio
from flask import Blueprint, current_app, jsonify, request
from .config import Config

gateway_bp = Blueprint("gateway", __name__)

async def fetch_service(client, name, url, headers):
    try:
        response = await client.get(url, headers=headers, timeout=5.0)
        if 200 <= response.status_code < 300:
            data = response.json()
            return {
                "service": name,
                "status": "complete",
                "data": data
            }

    except httpx.TimeoutException as error:
        return {
            "service": name,
            "status": "timeout",
            "error": str(error)
        }
    
    except httpx.RequestError as error:
        return {
            "service": name,
            "status": "unavailable",
            "error": str(error)
        }

@gateway_bp.post("/login")
def login():
    payload = request.get_json(silent=True) or {}
    target_url = f"{current_app.config['USERS_SERVICE_URL']}/login"
    with httpx.Client(timeout=5.0) as client:
        try:
            response = client.post(target_url, json=payload)
        except httpx.RequestError as e:
            return jsonify({"error": str(e)}), 503
    
    return jsonify(response.json()), response.status_code


@gateway_bp.get("/recipes")
async def gateway_recipes():
    internal_token = current_app.config["INTERNAL_SERVICE_TOKEN"]
    recipes_url = f"{current_app.config['RECIPES_SERVICE_URL']}/recipes"
    users_url = f"{current_app.config['USERS_SERVICE_URL']}/status"
    user_token = request.headers.get("Authorization", "")
    recipes_headers = {
        "Authorization": user_token,
        "X-Internal-Service-Token": internal_token,
    }
    
    async with httpx.AsyncClient() as client:
        results = await asyncio.gather(
            fetch_service(client, "users", users_url, {}),
            fetch_service(client, "recipes", recipes_url, recipes_headers),
        )
        
    response_status = (
        "complete" 
        if all(item["status"] == "complete" for item in results)
        else "partial"
        )

    return jsonify({
        "response_status": response_status,
        "services": results,
    }), 200