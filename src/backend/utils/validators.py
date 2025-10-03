import re
from datetime import datetime

def validate_book_data(book_data):
    """
    Validate book data before creation/updates
    Raises ValueError with specific message if validation fails
    """
    # Validate title (non-empty, reasonable length)
    if not book_data.get("title") or len(str(book_data["title"]).strip()) == 0:
        raise ValueError("Book title cannot be empty")
    if len(str(book_data["title"])) > 200:
        raise ValueError("Book title cannot exceed 200 characters")
    
    # Validate author (non-empty)
    if not book_data.get("author") or len(str(book_data["author"]).strip()) == 0:
        raise ValueError("Author name cannot be empty")
    
    # Validate price (positive number)
    try:
        price = float(book_data["price"])
        if price < 0:
            raise ValueError("Price cannot be negative")
        if price > 10000:  # Reasonable upper limit for secondhand books
            raise ValueError("Price exceeds reasonable limit (10,000)")
    except (TypeError, ValueError):
        raise ValueError("Price must be a valid number")
    
    # Validate subject (must be in allowed list)
    allowed_subjects = ["Computer Science", "Literature", "Economics", "History", "Others"]
    if book_data.get("subject") not in allowed_subjects:
        raise ValueError(f"Subject must be one of: {', '.join(allowed_subjects)}")
    
    # Validate contact information (basic format check)
    contact = book_data.get("contact", "").strip()
    if not contact:
        raise ValueError("Contact information cannot be empty")
    
    # Basic email or phone format check
    email_pattern = r'^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$'
    phone_pattern = r'^\+?[0-9\s\-()]{8,20}$'  # Simple international phone pattern
    if not (re.match(email_pattern, contact) or re.match(phone_pattern, contact)):
        raise ValueError("Contact must be a valid email address or phone number")
    
    # Validate cover URL (basic format)
    if book_data.get("cover_url"):
        url_pattern = r'^https?://.+\.(jpg|jpeg|png|gif)$'
        if not re.match(url_pattern, book_data["cover_url"], re.IGNORECASE):
            raise ValueError("Cover URL must be a valid image URL (JPG, PNG, GIF)")
    
    return True  # All validations passed

def validate_comment(comment_data):
    """Validate comment content before creation"""
    if not comment_data.get("content"):
        raise ValueError("Comment content cannot be empty")
    
    content = str(comment_data["content"]).strip()
    if len(content) == 0:
        raise ValueError("Comment cannot be blank")
    if len(content) > 1000:
        raise ValueError("Comment cannot exceed 1000 characters")
    
    return True

def validate_user_data(user_data):
    """Validate user registration data"""
    # Validate username
    if not user_data.get("username") or len(user_data["username"].strip()) == 0:
        raise ValueError("Username cannot be empty")
    if len(user_data["username"]) > 50:
        raise ValueError("Username cannot exceed 50 characters")
    
    # Validate email format
    email = user_data.get("email", "").strip()
    email_pattern = r'^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$'
    if not re.match(email_pattern, email):
        raise ValueError("Invalid email format")
    
    # Validate password (basic strength check)
    password = user_data.get("password", "")
    if len(password) < 8:
        raise ValueError("Password must be at least 8 characters")
    if not re.search(r'[A-Z]', password) or not re.search(r'[0-9]', password):
        raise ValueError("Password must contain at least one uppercase letter and one number")
    
    return True
