from pymongo import MongoClient, errors
from datetime import datetime
from config import get_config
from bson.objectid import ObjectId

# Initialize MongoDB connection (Singleton pattern to avoid duplicate connections)
config = get_config()
client = MongoClient(config.MONGO_URI)
db = client["secondhand_book_db"]  # Database name for the app


# ------------------------------
# User Model (for authentication)
# ------------------------------
user_collection = db["users"]
class UserModel:
    @staticmethod
    def create_user(user_data):
        """Create a new user (simplified; add password hashing in production)"""
        required_fields = ["username", "email", "password", "role"]
        for field in required_fields:
            if not user_data.get(field):
                raise ValueError(f"Missing required field: {field}")
        
        # Ensure email uniqueness (prevent duplicate accounts)
        if user_collection.find_one({"email": user_data["email"]}):
            raise ValueError("This email is already registered")
        
        # Add timestamp for account creation
        user_data["createdAt"] = datetime.now()
        result = user_collection.insert_one(user_data)
        # Convert ObjectId to string for JSON serialization
        user = user_collection.find_one({"_id": result.inserted_id})
        user["_id"] = str(user["_id"])
        return user

    @staticmethod
    def get_user_by_email(email):
        """Retrieve user by email (used for login validation)"""
        user = user_collection.find_one({"email": email})
        if not user:
            raise ValueError("User not found")
        user["_id"] = str(user["_id"])
        return user


# ------------------------------
# Book Model (Core Functionality)
# ------------------------------
book_collection = db["books"]
class BookModel:
    @staticmethod
    def create_book(book_data):
        """Publish a new secondhand book (includes cover URL, subject, and contact)"""
        required_fields = ["title", "author", "price", "subject", "contact", "cover_url", "seller_id"]
        for field in required_fields:
            if not book_data.get(field):
                raise ValueError(f"Missing required field: {field}")
        
        # Validate price (must be non-negative)
        if not isinstance(book_data["price"], (int, float)) or book_data["price"] < 0:
            raise ValueError("Price must be a non-negative number")
        
        # Add default fields (status, timestamps, empty comments list)
        book_data.update({
            "createdAt": datetime.now(),
            "updatedAt": datetime.now(),
            "status": "available",  # Options: "available" / "sold"
            "comments": []          # Nested comments (MongoDB document advantage)
        })

        try:
            result = book_collection.insert_one(book_data)
            book = book_collection.find_one({"_id": result.inserted_id})
            # Format ObjectIds for frontend compatibility
            book["_id"] = str(book["_id"])
            book["seller_id"] = str(book["seller_id"])
            return book
        except errors.PyMongoError as e:
            raise Exception(f"Database error: {str(e)}")

    @staticmethod
    def get_books_by_subject(subject):
        """Filter books by subject (supports fuzzy search for flexibility)"""
        try:
            # Build query: fuzzy match if subject is provided, else get all books
            query = {"subject": {"$regex": subject, "$options": "i"}} if subject else {}
            # Sort by creation time (newest first)
            books = list(book_collection.find(query).sort("createdAt", -1))
            
            # Format response for frontend
            for book in books:
                book["_id"] = str(book["_id"])
                book["seller_id"] = str(book["seller_id"])
            return books
        except errors.PyMongoError as e:
            raise Exception(f"Database error: {str(e)}")

    @staticmethod
    def add_comment(book_id, comment_data):
        """Add a comment to a book's detail page (atomic update to avoid concurrency issues)"""
        try:
            required_fields = ["user_id", "content", "username"]
            for field in required_fields:
                if not comment_data.get(field):
                    raise ValueError(f"Missing comment field: {field}")
            
            # Create comment object with unique ID and timestamp
            comment = {
                "_id": ObjectId(),
                "user_id": ObjectId(comment_data["user_id"]),
                "username": comment_data["username"],
                "content": comment_data["content"],
                "createdAt": datetime.now()
            }

            # Update book document (push comment + refresh update time)
            result = book_collection.update_one(
                {"_id": ObjectId(book_id)},
                {"$push": {"comments": comment}, "$set": {"updatedAt": datetime.now()}}
            )

            if result.modified_count == 0:
                raise Exception("Failed to add comment (book not found or no changes)")
            return comment
        except errors.PyMongoError as e:
            raise Exception(f"Database error: {str(e)}")

    @staticmethod
    def delete_book(book_id, user_id):
        """Delete a book (only the seller can perform this action)"""
        try:
            # Check if book exists
            book = book_collection.find_one({"_id": ObjectId(book_id)})
            if not book:
                raise ValueError("Book not found")
            
            # Verify seller identity
            if str(book["seller_id"]) != user_id:
                raise PermissionError("You do not have permission to delete this book")
            
            # Execute deletion
            result = book_collection.delete_one({"_id": ObjectId(book_id)})
            if result.deleted_count == 0:
                raise Exception("Failed to delete book (try again later)")
            return {"message": "Book deleted successfully"}
        except errors.PyMongoError as e:
            raise Exception(f"Database error: {str(e)}")


# ------------------------------
# Collection Model (My Collections)
# ------------------------------
collection_collection = db["collections"]
class CollectionModel:
    @staticmethod
    def add_collection(user_id, book_id):
        """Add a book to user's collection (prevent duplicate collections)"""
        try:
            # Check if book exists
            if not book_collection.find_one({"_id": ObjectId(book_id)}):
                raise ValueError("Book does not exist")
            
            # Check for duplicate collection
            if collection_collection.find_one({"user_id": ObjectId(user_id), "book_id": ObjectId(book_id)}):
                raise ValueError("You have already added this book to your collection")
            
            # Create new collection record
            collection = {
                "user_id": ObjectId(user_id),
                "book_id": ObjectId(book_id),
                "createdAt": datetime.now()
            }

            result = collection_collection.insert_one(collection)
            return {
                "message": "Book added to collection successfully",
                "collection_id": str(result.inserted_id)
            }
        except errors.PyMongoError as e:
            raise Exception(f"Database error: {str(e)}")

    @staticmethod
    def get_user_collections(user_id):
        """Retrieve all books in a user's collection (join with book details)"""
        try:
            # Aggregate to join collection data with book info
            collections = list(collection_collection.aggregate([
                {"$match": {"user_id": ObjectId(user_id)}},
                {"$lookup": {
                    "from": "books",
                    "localField": "book_id",
                    "foreignField": "_id",
                    "as": "book_info"
                }},
                {"$unwind": "$book_info"},  # Flatten the joined book data
                {"$sort": {"createdAt": -1}}  # Sort by collection time (newest first)
            ]))

            # Format response for frontend
            for item in collections:
                item["_id"] = str(item["_id"])
                item["book_id"] = str(item["book_id"])
                item["book_info"]["_id"] = str(item["book_info"]["_id"])
                item["book_info"]["seller_id"] = str(item["book_info"]["seller_id"])
            return collections
        except errors.PyMongoError as e:
            raise Exception(f"Database error: {str(e)}")