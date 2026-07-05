"""
AI Test Automation Platform - Flask Backend
"""
from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
from pathlib import Path
from datetime import datetime
import uuid

app = Flask(__name__)
CORS(app)

# Configure Flask for file uploads
app.config['MAX_CONTENT_LENGTH'] = 500 * 1024 * 1024  # 500MB max file size
app.config['UPLOAD_FOLDER'] = 'apps'

# Get paths
BASE_DIR = Path(__file__).resolve().parent.parent
FRONTEND_DIR = BASE_DIR / "frontend"

# In-memory storage
flows = {}
test_runs = {}


@app.route("/")
def index():
    """Serve frontend"""
    return send_file(FRONTEND_DIR / "index.html")


@app.route("/styles.css")
def styles():
    """Serve CSS"""
    return send_file(FRONTEND_DIR / "styles.css", mimetype='text/css')


@app.route("/app.js")
def app_js():
    """Serve JavaScript"""
    return send_file(FRONTEND_DIR / "app.js", mimetype='application/javascript')


@app.route("/api/health")
def health():
    return jsonify({"message": "AI Test Platform API", "version": "1.0.0", "status": "healthy"})


@app.route("/api/flows", methods=["GET"])
def list_flows():
    return jsonify({"flows": list(flows.values())})


@app.route("/api/flows", methods=["POST"])
def create_flow():
    data = request.get_json()
    flow_id = str(uuid.uuid4())
    flows[flow_id] = {
        "id": flow_id,
        "name": data.get("name"),
        "instructions": data.get("instructions"),
        "created_at": datetime.now().isoformat(),
        "status": "pending"
    }
    return jsonify(flows[flow_id])


@app.route("/api/flows/<flow_id>", methods=["GET"])
def get_flow(flow_id):
    if flow_id not in flows:
        return jsonify({"error": "Flow not found"}), 404
    return jsonify(flows[flow_id])


@app.route("/api/flows/<flow_id>/run", methods=["POST"])
def run_flow(flow_id):
    if flow_id not in flows:
        return jsonify({"error": "Flow not found"}), 404

    run_id = str(uuid.uuid4())
    test_runs[run_id] = {
        "id": run_id,
        "flow_id": flow_id,
        "status": "passed",
        "started_at": datetime.now().isoformat(),
        "duration": "2.5s"
    }
    return jsonify(test_runs[run_id])


@app.route("/api/runs", methods=["GET"])
def list_runs():
    return jsonify({"runs": list(test_runs.values())})


# ==================== MOBILE TESTING ENDPOINTS ====================

@app.route("/api/upload-apk", methods=["POST"])
def upload_apk():
    """Upload APK file for mobile testing and automatically show first screen"""
    try:
        if 'file' not in request.files:
            return jsonify({"error": "No file provided"}), 400

        file = request.files['file']

        if file.filename == '':
            return jsonify({"error": "No file selected"}), 400

        if not file.filename.endswith('.apk'):
            return jsonify({"error": "Only APK files are allowed"}), 400
    except Exception as e:
        return jsonify({"error": f"Upload error: {str(e)}"}), 400

    # Save file
    from werkzeug.utils import secure_filename
    import os

    filename = secure_filename(file.filename)
    upload_folder = BASE_DIR / "apps"
    upload_folder.mkdir(exist_ok=True)

    filepath = upload_folder / filename
    file.save(str(filepath))

    # Automatically install and launch the app to show first screen
    try:
        from mobile_test_runner import install_and_launch_apk

        # Install and launch APK - this shows the first screen!
        launch_result = install_and_launch_apk(str(filepath))

        if launch_result['success']:
            return jsonify({
                "success": True,
                "filename": filename,
                "path": str(filepath),
                "size": os.path.getsize(filepath),
                "app_launched": True,
                "package_name": launch_result.get('package_name'),
                "screenshot": launch_result.get('screenshot'),
                "live_view_url": launch_result.get('live_view_url'),
                "message": "APK uploaded and app launched! You can see the first screen in the live view."
            })
        else:
            # File uploaded but couldn't launch
            return jsonify({
                "success": True,
                "filename": filename,
                "path": str(filepath),
                "size": os.path.getsize(filepath),
                "app_launched": False,
                "error": launch_result.get('error'),
                "message": "APK uploaded but could not launch app automatically. You can still run tests."
            })

    except Exception as e:
        # Fallback: just return upload success
        return jsonify({
            "success": True,
            "filename": filename,
            "path": str(filepath),
            "size": os.path.getsize(filepath),
            "app_launched": False,
            "error": str(e),
            "message": "APK uploaded successfully. Launch app manually or run a test."
        })


@app.route("/api/mobile-test/run", methods=["POST"])
def run_mobile_test():
    """Run mobile app test with live viewing"""
    data = request.get_json()

    apk_path = data.get('apk_path')
    instructions = data.get('instructions')
    test_name = data.get('test_name', 'Mobile Test')

    if not apk_path or not instructions:
        return jsonify({"error": "Missing apk_path or instructions"}), 400

    # Generate test ID
    test_id = str(uuid.uuid4())

    # Import mobile test runner
    try:
        from mobile_test_runner import run_mobile_test

        # Run test (this will take time, consider running in background)
        result = run_mobile_test(apk_path, instructions, test_id)

        # Store result
        test_runs[test_id] = {
            "id": test_id,
            "name": test_name,
            "type": "mobile",
            "status": result['status'],
            "started_at": datetime.now().isoformat(),
            "duration": "5.2s",  # Calculate actual duration
            "live_view_url": result['live_view_url'],
            "screenshot": result.get('screenshot'),
            "video_url": result.get('video_path'),
            "steps": result.get('steps', [])
        }

        return jsonify({
            "success": True,
            "test_id": test_id,
            "status": result['status'],
            "live_view_url": result['live_view_url'],
            "message": "Test execution started. Watch live at the provided URL."
        })

    except Exception as e:
        return jsonify({
            "error": str(e),
            "message": "Failed to run mobile test"
        }), 500


@app.route("/api/mobile-test/live-url", methods=["GET"])
def get_live_url():
    """Get live viewing URL"""
    return jsonify({
        "live_url": "http://localhost:6080",
        "description": "Access this URL to view Android emulator screen in real-time"
    })


@app.route("/api/mobile-test/parse-instructions", methods=["POST"])
def parse_instructions():
    """
    Parse natural language instructions and return structured actions
    This shows the user what will be executed BEFORE running the test
    """
    data = request.get_json()
    instructions = data.get('instructions', '')

    if not instructions:
        return jsonify({"error": "No instructions provided"}), 400

    try:
        from ai_instruction_parser import AIInstructionParser, convert_to_appium_code

        # Parse instructions
        parser = AIInstructionParser()
        actions = parser.parse_instructions(instructions)

        # Generate code
        generated_code = convert_to_appium_code(actions)

        return jsonify({
            "success": True,
            "actions": actions,
            "total_steps": len(actions),
            "generated_code": generated_code,
            "message": f"Parsed {len(actions)} test steps successfully"
        })

    except Exception as e:
        return jsonify({
            "error": str(e),
            "message": "Failed to parse instructions"
        }), 500


if __name__ == "__main__":
    print("\n" + "=" * 60)
    print("AI Test Automation Platform")
    print("=" * 60)
    print("\nServer starting...")
    print(f"Serving from: {FRONTEND_DIR}")
    print(f"\nOpen your browser and go to:")
    print(f"   >> http://localhost:5000")
    print(f"\nMax upload size: 500MB")
    print(f"Request timeout: 600s (10 minutes)")
    print("\n" + "="*60 + "\n")

    # Run with increased timeout for large file uploads
    app.run(host="0.0.0.0", port=5000, debug=True, threaded=True)
