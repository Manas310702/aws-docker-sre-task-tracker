from flask import Flask, jsonify
from app.routes import tasks_bp


def create_app():
    app = Flask(__name__)

    app.register_blueprint(tasks_bp)

    @app.route("/")
    def home():
        return jsonify({
            "message": "Welcome to AWS Docker SRE Task Tracker",
            "status": "running"
        })

    @app.route("/health")
    def health():
        return jsonify({
            "status": "healthy"
        }), 200

    return app
