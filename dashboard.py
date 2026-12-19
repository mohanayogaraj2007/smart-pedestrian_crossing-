from flask import Flask, jsonify, render_template_string, Response
import cv2
import time
app = Flask(__name__)

# Live data received from OpenCV
dashboard_data = {
    "pedestrians": 0,
    "vehicles": 0,
    "pedestrian_signal": "WAITING",
    "vehicle_signal": "WAITING",
    "priority": "WAITING",
    "buzzer": "OFF",
    "collision": "SAFE",
    "number_plate": "NOT DETECTED"
}

HTML = """
<!DOCTYPE html>
<html>
<head>
    <title>AI Smart Pedestrian Crossing</title>
    <meta name="viewport" content="width=device-width, initial-scale=1">

    <style>
        body {
            background: #101827;
            color: white;
            font-family: Arial;
            text-align: center;
            padding: 15px;
        }

        h1 { color: #38bdf8; }

        .grid {
            display: grid;
            grid-template-columns: repeat(2, 1fr);
            gap: 15px;
            max-width: 700px;
            margin: 25px auto;
        }

        .card {
            background: #1e293b;
            padding: 25px 10px;
            border-radius: 12px;
        }

        .value {
            font-size: 25px;
            color: #4ade80;
            font-weight: bold;
            margin-top: 12px;
            overflow-wrap: anywhere;
        }

        button {
            background: #0284c7;
            color: white;
            padding: 12px 25px;
            border: none;
            border-radius: 8px;
        }

        .status {
            color: #94a3b8;
            margin-top: 20px;
        }
    </style>
</head>

<body>

    <h1>AI Smart Pedestrian Crossing</h1>
    <p>Real-Time Traffic Monitoring Dashboard</p>
    <h2>Live Camera Feed</h2>

<img src="/video_feed"
     width="90%"
     style="max-width:700px; border:3px solid #38bdf8; border-radius:12px;">
    <div class="grid">

        <div class="card">
            Pedestrians
            <div class="value" id="pedestrians">0</div>
        </div>

        <div class="card">
            Vehicles
            <div class="value" id="vehicles">0</div>
        </div>

        <div class="card">
            Pedestrian Signal
            <div class="value" id="pedestrian_signal">WAITING</div>
        </div>

        <div class="card">
            Vehicle Signal
            <div class="value" id="vehicle_signal">WAITING</div>
        </div>

        <div class="card">
            Crowd Priority
            <div class="value" id="priority">WAITING</div>
        </div>

        <div class="card">
            Buzzer
            <div class="value" id="buzzer">OFF</div>
        </div>

        <div class="card">
            Collision Alert
            <div class="value" id="collision">SAFE</div>
        </div>

        <div class="card">
            Number Plate
            <div class="value" id="number_plate">NOT DETECTED</div>
        </div>

    </div>

    <button onclick="updateDashboard()">Refresh</button>

    <p class="status" id="connection">Connecting...</p>

    <script>

        async function updateDashboard() {

            try {

                const response = await fetch('/data');
                const data = await response.json();

                for (const key in data) {

                    document.getElementById(key).textContent = data[key];

                }

                document.getElementById("connection").textContent =
                    "Connected - Live Data";

            }

            catch (error) {

                document.getElementById("connection").textContent =
                    "Connection Error";

            }
        }

        updateDashboard();

        setInterval(updateDashboard, 1000);

    </script>

</body>
</html>
"""


@app.route("/")
def home():
    return render_template_string(HTML)


@app.route("/data")
def data():
    return jsonify(dashboard_data)
camera_frame = None

def generate_frames():

    global camera_frame

    while True:

        if camera_frame is None:
            time.sleep(0.1)
            continue

        ret, buffer = cv2.imencode(".jpg", camera_frame)

        if not ret:
            continue

        frame_bytes = buffer.tobytes()

        yield (
            b"--frame\r\n"
            b"Content-Type: image/jpeg\r\n\r\n" +
            frame_bytes +
            b"\r\n"
        )


@app.route("/video_feed")
def video_feed():

    return Response(
        generate_frames(),
        mimetype="multipart/x-mixed-replace; boundary=frame"
    )

if __name__ == "__main__":

    app.run(
        host="0.0.0.0",
        port=5000,
        debug=False
    )