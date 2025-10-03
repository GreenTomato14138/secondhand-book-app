from flask import Flask
from flask_cors import CORS
from config import get_config
from routes.book_routes import book_bp
from routes.comment_routes import comment_bp
from routes.collection_routes import collection_bp

# Initialize Flask application
app = Flask(__name__)

# Load configuration (development/production)
config = get_config()
app.config.from_object(config)

# Enable CORS (Cross-Origin Resource Sharing) to allow frontend access
CORS(app, resources={r"/api/*": {"origins": "*"}})

# Register API blueprints (modular route management)
app.register_blueprint(book_bp)
app.register_blueprint(comment_bp)
app.register_blueprint(collection_bp)

# Root route for health check
@app.route("/")
def health_check():
    return {
        "status": "success",
        "message": "Secondhand Book API is running",
        "version": "1.0.0"
    }

# Run the server if this file is executed directly
if __name__ == "__main__":
    app.run(
        host=config.HOST,
        port=config.PORT,
        debug=config.DEBUG
    )
