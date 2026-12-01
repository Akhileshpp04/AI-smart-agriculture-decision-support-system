import os
import sys
from flask import Flask
from flask_cors import CORS
from dotenv import load_dotenv

# Ensure project root is on sys.path whether invoked from root or backend/
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.abspath(os.path.join(BASE_DIR, '..'))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

# Load environment variables from backend/.env if present, fallback to default search
env_path = os.path.join(BASE_DIR, '.env')
load_dotenv(env_path if os.path.exists(env_path) else None)

from backend.config import Config
from backend.database.db import init_db
from backend.routes.crop_routes import crop_bp
from backend.routes.disease_routes import disease_bp
from backend.routes.market_routes import market_bp
from backend.routes.health_routes import health_bp

def create_app():
    app = Flask(__name__, instance_path=os.path.join(BASE_DIR, 'instance'))
    app.config['SECRET_KEY'] = Config.SECRET_KEY
    app.config['SQLALCHEMY_DATABASE_URI'] = Config.DATABASE_URL
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

    # Enable CORS for React frontend integration
    CORS(app, resources={r"/api/*": {"origins": "*"}})

    # Initialize Database
    init_db(app)

    # Register Blueprints
    app.register_blueprint(health_bp, url_prefix='/api')
    app.register_blueprint(crop_bp, url_prefix='/api')
    app.register_blueprint(disease_bp, url_prefix='/api')
    app.register_blueprint(market_bp, url_prefix='/api')

    return app

app = create_app()

if __name__ == '__main__':
    print("Starting Smart Agriculture System Flask Backend on port 5000...")

    app.run(
        host="0.0.0.0",
        port=5000,
        debug=False,
        use_reloader=False,
        threaded=True
    )
