from flask import Blueprint, request, jsonify
from models import BookModel
from middleware.auth import token_required  # Protect routes with authentication
from bson.objectid import ObjectId

# Create blueprint for book-related routes
book_bp = Blueprint("book", __name__, url_prefix="/api/books")

# 1. Publish a new secondhand book (requires authentication)
@book_bp.route("", methods=["POST"])
@token_required
def create_book(current_user):
    try:
        # Get book data from request body
        data = request.get_json()
        # Attach seller ID (from authenticated user)
        data["seller_id"] = current_user["_id"]
        
        # Call model to create book
        book = BookModel.create_book(data)
        
        return jsonify({
            "status": "success",
            "message": "Secondhand book published successfully",
            "data": book
        }), 201  # 201 = Created status code
    except Exception as e:
        return jsonify({"status": "fail", "message": str(e)}), 400  # 400 = Bad Request

# 2. Filter books by subject (public access, no auth needed)
@book_bp.route("/filter", methods=["GET"])
def filter_books():
    try:
        # Get subject parameter from URL (e.g., /api/books/filter?subject=Computer Science)
        subject = request.args.get("subject", "")
        # Call model to fetch filtered books
        books = BookModel.get_books_by_subject(subject)
        
        return jsonify({
            "status": "success",
            "data": books
        }), 200  # 200 = OK status code
    except Exception as e:
        return jsonify({"status": "fail", "message": str(e)}), 400

# 3. Get book details (including comments)
@book_bp.route("/<book_id>", methods=["GET"])
def get_book_detail(book_id):
    try:
        # Call model to get book with comments
        book = BookModel.get_book_by_id(book_id)
        return jsonify({
            "status": "success",
            "data": book
        }), 200
    except Exception as e:
        return jsonify({"status": "fail", "message": str(e)}), 404  # 404 = Not Found

# 4. Delete a book (only the seller can delete)
@book_bp.route("/<book_id>", methods=["DELETE"])
@token_required
def delete_book(current_user, book_id):
    try:
        # Call model to delete book (checks seller permission)
        result = BookModel.delete_book(book_id, current_user["_id"])
        return jsonify({
            "status": "success",
            "message": result["message"]
        }), 200
    except PermissionError as e:
        return jsonify({"status": "fail", "message": str(e)}), 403  # 403 = Forbidden
    except Exception as e:
        return jsonify({"status": "fail", "message": str(e)}), 400