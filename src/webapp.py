import os
import sys
from threading import Thread
from flask import Flask, render_template, request, jsonify

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.uploader import Syncer

app = Flask(__name__, template_folder="templates")

sync_status = {"running": False, "result": None, "logs": []}


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/sync", methods=["POST"])
def sync():
    if sync_status["running"]:
        return jsonify({"error": "Sync already in progress"}), 400

    data = request.json or {}
    config_path = data.get("config", "config/config.yaml")
    commit_message = data.get("message", "Auto sync upload")

    sync_status["running"] = True
    sync_status["result"] = None
    sync_status["logs"] = []

    def run_sync():
        try:
            syncer = Syncer(config_path=config_path)

            def progress_callback(message: str):
                sync_status["logs"].append(message)

            result = syncer.sync(
                commit_message=commit_message, progress_callback=progress_callback
            )
            sync_status["result"] = result
        except Exception as e:
            sync_status["result"] = {"success": False, "error": str(e)}
        finally:
            sync_status["running"] = False

    thread = Thread(target=run_sync)
    thread.start()

    return jsonify({"status": "started"})


@app.route("/api/status", methods=["GET"])
def status():
    return jsonify(
        {
            "running": sync_status["running"],
            "result": sync_status["result"],
            "logs": sync_status["logs"],
        }
    )


def main():
    print("=" * 50)
    print("  Site Uploader - Web UI")
    print("=" * 50)
    print()
    print("  Open your browser and go to:")
    print("  http://localhost:5000")
    print()
    print("  Press Ctrl+C to stop the server")
    print("=" * 50)

    app.run(host="0.0.0.0", port=5000, debug=True)


if __name__ == "__main__":
    main()
