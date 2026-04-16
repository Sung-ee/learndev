from flask import Flask, jsonify
import os

app = Flask(__name__)


@app.route("/")
def root():
    return jsonify(
        {
            "app": "hello-api",
            "message": "Kubernetes practice API is running",
            "version": os.getenv("APP_VERSION", "0.1.0"),
        }
    )


@app.route("/healthz")
def healthz():
    return jsonify({"status": "ok"}), 200


@app.route("/env")
def env():
    return jsonify(
        {
            "app_mode": os.getenv("APP_MODE", "dev"),
            "feature_flag": os.getenv("FEATURE_FLAG", "off"),
        }
    )


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080)
