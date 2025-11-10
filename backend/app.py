from flask import Flask, jsonify, send_from_directory, request
from config import Config
from extensions import db, jwt, cors
from flask_mail import Mail
from flask_migrate import Migrate
import os
from werkzeug.exceptions import HTTPException, NotFound
from flask_jwt_extended.exceptions import JWTExtendedException
from models import User
from routes.user import user_bp
from routes.cycle import cycle_bp
from routes.symptom import symptom_bp
from routes.reminder import reminder_bp
from routes.insights import insights_bp
from routes.notifications import notifications_bp


mail = Mail()
migrate = Migrate()
 
def create_app():
    # Set path for React frontend
    static_folder = os.path.abspath(os.path.join(os.path.dirname(__file__), '../hersync-main/dist'))
    app = Flask(__name__, static_folder=static_folder, static_url_path='/')
    app.config.from_object(Config)

    # Fallback: Add CORS headers to all API responses (for dev)
    @app.after_request
    def add_cors_headers(response):
        if request.path.startswith('/api/'):
            response.headers['Access-Control-Allow-Origin'] = request.headers.get('Origin', '*')
            response.headers['Access-Control-Allow-Credentials'] = 'true'
            response.headers['Access-Control-Allow-Headers'] = 'Content-Type,Authorization'
            response.headers['Access-Control-Allow-Methods'] = 'GET,POST,PUT,DELETE,OPTIONS'
        return response

    # Initialize extensions
    db.init_app(app)
    jwt.init_app(app)
    # Enable CORS for local frontend (Vite) and fallback to allow all for dev
    cors.init_app(app, resources={r"/api/*": {"origins": ["http://localhost:5173", "http://127.0.0.1:5173", "*"]}}, supports_credentials=True)
    mail.init_app(app)
    migrate.init_app(app, db)
 
    # Register Blueprints centrally (this is the ONLY place to register blueprints)
    from routes import register_routes
    register_routes(app)
 
    # ----------------------- Global Exception Handler -----------------------
    @app.errorhandler(Exception)
    def handle_global_exception(e):
        import traceback
        traceback.print_exc()  # log full traceback
        # Let NotFound fall through to its own handler
        if isinstance(e, HTTPException):
            # If it's a 404 NotFound, let the specific handler manage it
            if isinstance(e, NotFound):
                raise e

            # Generic HTTPExceptions (400/401/403/ etc.)
            return jsonify({
                'msg': getattr(e, 'description', 'HTTP error occurred'),
                'error': str(e)
            }), getattr(e, 'code', 500)

        # JWT errors (invalid/expired tokens)
        if isinstance(e, JWTExtendedException):
            return jsonify({
                'msg': 'JWT error: invalid or expired token',
                'error': str(e)
            }), 401

        # All other exceptions — internal server error
        return jsonify({
            'msg': 'Internal server error',
            'error': str(e)
        }), 500

    # ----------------------- 404 handler for API routes -----------------------
    @app.errorhandler(NotFound)
    def handle_404(e):
        if request.path.startswith('/api/'):
            return jsonify({
                'msg': 'API route not found',
                'error': str(e)
            }), 404
        return send_from_directory(app.static_folder, 'index.html')

    # Debug: Log all incoming requests and registered routes
    def log_request():
        print(f"[DEBUG] Incoming request: {request.method} {request.path}")
    def log_routes(response):
        if request.path.startswith('/api/'):
            print(f"[DEBUG] Registered routes:")
            for rule in app.url_map.iter_rules():
                print(f"  {rule}")
        return response
    app.before_request(log_request)
    app.after_request(log_routes)

    return app
 
if __name__ == "__main__":
    try:
        print("Creating Flask app...")
        app = create_app()
        with app.app_context():
            print("Creating database tables...")
            db.create_all()
        print("Starting Flask server on port 5000...")
        app.run(host='0.0.0.0', port=5000, debug=False)  # ✅ Ensure debug is False
    except Exception as e:
        import traceback
        print("App failed to start:", e)
        traceback.print_exc()