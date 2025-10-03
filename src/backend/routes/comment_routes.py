from flask import Blueprint, request, jsonify
from models import BookModel  # Reuse BookModel which handles comments
from middleware.auth import token_required  # Protect comment creation
from bson.objectid import ObjectId

# Create blueprint for comment-related routes
comment_bp = Blueprint("comment", __name__, url_prefix="/api/comments")

# 1. Add comment to a book (requires authentication)
@comment_bp.route("/book/<book_id>", methods=["POST"])
@token_required
def add_comment(current_user, book_id):
    try:
        # Get comment data from request body
        data = request.get_json()
        
        # Validate required fields
        if not data.get("content"):
            raise ValueError("Comment content cannot be empty")
        
        # Prepare comment data with user info from auth middleware
        comment_data = {
            "user_id": current_user["_id"],
            "username": current_user["username"],
            "content": data["content"]
        }
        
        # Call model to add comment to book
        comment = BookModel.add_comment(book_id, comment_data)
        
        # Format response (convert ObjectId to string)
        comment["_id"] = str(comment["_id"])
        comment["user_id"] = str(comment["user_id"])
        
        return jsonify({
            "status": "success",
            "message": "Comment added successfully",
            "data": comment
        }), 201  # 201 = Created
    except ValueError as ve:
        return jsonify({"status": "fail", "message": str(ve)}), 400  # 400 = Bad Request
    except Exception as e:
        return jsonify({"status": "fail", "message": str(e)}), 500  # 500 = Server Error

# 2. Get all comments for a specific book (public access)
@comment_bp.route("/book/<book_id>", methods=["GET"])
def get_book_comments(book_id):
    try:
        # Get book with comments from model
        book = BookModel.get_book_by_id(book_id)
        
        # Extract and format comments
        comments = book.get("comments", [])
        for comment in comments:
            comment["_id"] = str(comment["_id"])
            comment["user_id"] = str(comment["user_id"])
        
        return jsonify({
            "status": "success",
            "data": comments
        }), 200  # 200 = OK
    except Exception as e:
        return jsonify({"status": "fail", "message": str(e)}), 404  # 404 = Not Found
