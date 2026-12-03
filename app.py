from flask import Flask, jsonify
from config import Config
from routes.page_routes import page_bp
from routes.weather_routes import weather_bp


def create_app() -> Flask:
    """Application factory for SKYCAST."""
    app = Flask(__name__)
    app.config.from_object(Config)

    app.register_blueprint(page_bp)
    app.register_blueprint(weather_bp)

    @app.errorhandler(404)
    def not_found(error):
        return jsonify({"error": "Resource not found."}), 404

    @app.errorhandler(500)
    def internal_error(error):
        return jsonify({"error": "An unexpected server error occurred."}), 500

    return app


app = create_app()

if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)
