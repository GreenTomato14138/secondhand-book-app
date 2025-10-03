from flask import Blueprint, jsonify
from models import CollectionModel
from middleware.auth import token_required  # Ensure only authenticated users can manage collections
from bson.objectid import ObjectId

# Create blueprint for collection-related routes
collection_bp = Blueprint("collection", __name__, url_prefix="/api/collections")

# 1. Add book to user's collection (requires authentication)
@collection_bp.route("/books/<book_id>", methods=["POST"])
@token_required
def add_to_collection(current_user, book_id):
    try:
        # Call model to add book to collection (current_user from auth middleware)
        result = CollectionModel.add_collection(
            user_id=current_user["_id"],
            book_id=book_id
        )
        
        return jsonify({
            "status": "success",
            "message": result["message"],
            "data": {"collection_id": result["collection_id"]}
        }), 201  # 201 = Created
    except ValueError as ve:
        return jsonify({"status": "fail", "message": str(ve)}), 400  # 400 = Bad Request
    except Exception as e:
        return jsonify({"status": "fail", "message": str(e)}), 500  # 500 = Server Error

# 2. Get all books in user's collection (requires authentication)
@collection_bp.route("", methods=["GET"])
@token_required
def get_user_collections(current_user):
    try:
        # Call model to fetch user's collections with book details
        collections = CollectionModel.get_user_collections(
            user_id=current_user["_id"]
        )
        
        return jsonify({
            "status": "success",
            "data": collections
        }), 200  # 200 = OK
    except Exception as e:
        return jsonify({"status": "fail", "message": str(e)}), 500

# 3. Remove book from user's collection (requires authentication)
@collection_bp.route("/books/<book_id>", methods=["DELETE"])
@token_required
def remove_from_collection(current_user, book_id):
    try:
        # Call model to remove book from collection
        result = CollectionModel.remove_collection(
            user_id=current_user["_id"],
            book_id=book_id
        )
        
        return jsonify({
            "status": "success",
            "message": result["message"]
        }), 200  # 200 = OK
    except ValueError as ve:
        return jsonify({"status": "fail", "message": str(ve)}), 404  # 404 = Not Found
    except Exception as e:
        return jsonify({"status": "fail", "message": str(e)}), 500
