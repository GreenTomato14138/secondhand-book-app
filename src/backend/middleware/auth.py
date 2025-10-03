from functools import wraps
from flask import request, jsonify
import jwt
from config import get_config
from models import UserModel
from bson.objectid import ObjectId

# Load configuration (JWT secret, etc.)
config = get_config()

def token_required(f):
    """Decorator to protect routes: requires valid JWT token in request header"""
    @wraps(f)
    def decorated(*args, **kwargs):
        token = None
        
        # Extract token from Authorization header (format: "Bearer <token>")
        if "Authorization" in request.headers:
            auth_header = request.headers["Authorization"]
            try:
                token = auth_header.split(" ")[1]  # Split "Bearer" from token
            except IndexError:
                return jsonify({
                    "status": "fail", 
                    "message": "Invalid token format: Use 'Bearer <your-token>'"
                }), 401  # 401 = Unauthorized
        
        # Return error if no token is provided
        if not token:
            return jsonify({
                "status": "fail", 
                "message": "No authentication token provided. Please log in first."
            }), 401
        
        try:
            # Decode and validate token (check expiration, signature)
            payload = jwt.decode(
                token, 
                config.JWT_SECRET_KEY, 
                algorithms=["HS256"]
            )
            
            # Fetch user from database (ensure token belongs to a valid user)
            current_user = UserModel.get_user_by_email(payload["email"])
            
            # Pass user data to the protected route
            kwargs["current_user"] = current_user
        except jwt.ExpiredSignatureError:
            return jsonify({
                "status": "fail", 
                "message": "Token has expired. Please log in again."
            }), 401
        except jwt.InvalidTokenError:
            return jsonify({
                "status": "fail", 
                "message": "Invalid token. Please log in again."
            }), 401
        except Exception as e:
            return jsonify({
                "status": "fail", 
                "message": str(e)
            }), 401
        
        # Execute the protected route
        return f(*args, **kwargs)
    return decorated