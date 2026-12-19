from flask import Flask, render_template, Response, jsonify
from ultralytics import YOLO
import cv2

app = Flask(__name__)

# ---------------- LOAD AI MODELS ----------------

model = YOLO("yolov8n.pt")
plate_model = YOLO("best.pt")

print("YOLO models loaded successfully!")

# ---------------- START WEBCAM ----------------

camera = cv2.VideoCapture(0)

print("Camera connected:", camera.isOpened())

# COCO vehicle class IDs
vehicle_classes = [2, 3, 5, 7]

# ---------------- LIVE DATA ----------------

pedestrian_count = 0
vehicle_count = 0
plate_count = 0

crowd_status = "NORMAL"
vehicle_signal = "GREEN"
pedestrian_signal = "RED"
buzzer_status = "OFF"


# ---------------- GENERATE CAMERA FRAMES ----------------

def generate_frames():

    global pedestrian_count, vehicle_count, plate_count
    global crowd_status, vehicle_signal
    global pedestrian_signal, buzzer_status

    while True:

        success, frame = camera.read()

        if not success:
            print("Camera frame failed")
            break

        # YOLO pedestrian and vehicle detection
        results = model(frame, conf=0.5, verbose=False)

        # License plate detection
        plate_results = plate_model(frame, conf=0.5, verbose=False)

        pedestrian_count = 0
        vehicle_count = 0
        plate_count = 0

        # ---------------- LICENSE PLATE DETECTION ----------------

        for result in plate_results:

            for box in result.boxes:

                plate_count += 1

                x1, y1, x2, y2 = map(int, box.xyxy[0])

                cv2.rectangle(
                    frame,
                    (x1, y1),
                    (x2, y2),
                    (0, 255, 255),
                    2
                )

                cv2.putText(
                    frame,
                    "License Plate",
                    (x1, y1 - 10),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.6,
                    (0, 255, 255),
                    2
                )

        # ---------------- PEDESTRIAN AND VEHICLE DETECTION ----------------

        for result in results:

            for box in result.boxes:

                class_id = int(box.cls[0])

                x1, y1, x2, y2 = map(int, box.xyxy[0])

                if class_id == 0:

                    pedestrian_count += 1
                    label = "Pedestrian"
                    color = (0, 255, 0)

                elif class_id in vehicle_classes:

                    vehicle_count += 1
                    label = model.names[class_id]
                    color = (255, 0, 0)

                else:
                    continue

                cv2.rectangle(
                    frame,
                    (x1, y1),
                    (x2, y2),
                    color,
                    2
                )

                cv2.putText(
                    frame,
                    label,
                    (x1, y1 - 10),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.6,
                    color,
                    2
                )

        # ---------------- CROWD PRIORITY AND SIGNALS ----------------

        if pedestrian_count == 0:

            crowd_status = "NO CROWD"
            vehicle_signal = "GREEN"
            pedestrian_signal = "RED"
            buzzer_status = "OFF"

        elif pedestrian_count <= 2:

            crowd_status = "NORMAL PRIORITY"
            vehicle_signal = "RED"
            pedestrian_signal = "GREEN"
            buzzer_status = "ON"

        else:

            crowd_status = "HIGH CROWD PRIORITY"
            vehicle_signal = "RED"
            pedestrian_signal = "GREEN"
            buzzer_status = "ON"

        # ---------------- DISPLAY COUNTS ----------------

        cv2.putText(
            frame,
            f"Pedestrians: {pedestrian_count}",
            (20, 40),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (0, 255, 0),
            2
        )

        cv2.putText(
            frame,
            f"Vehicles: {vehicle_count}",
            (20, 80),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (255, 0, 0),
            2
        )

        cv2.putText(
            frame,
            f"License Plates: {plate_count}",
            (20, 120),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (0, 255, 255),
            2
        )

        # ---------------- CONVERT FRAME TO JPEG ----------------

        ret, buffer = cv2.imencode(".jpg", frame)

        if not ret:
            continue

        frame_bytes = buffer.tobytes()

        yield (
            b"--frame\r\n"
            b"Content-Type: image/jpeg\r\n\r\n"
            + frame_bytes
            + b"\r\n"
        )


# ---------------- FLASK DASHBOARD ----------------

@app.route("/")
def dashboard():

    return render_template("index.html")


# ---------------- LIVE VIDEO FEED ----------------

@app.route("/video_feed")
def video_feed():

    print("VIDEO FEED REQUEST RECEIVED")

    return Response(
        generate_frames(),
        mimetype="multipart/x-mixed-replace; boundary=frame"
    )


# ---------------- LIVE STATUS ----------------

@app.route("/status")
def status():

    return jsonify({

        "pedestrians": pedestrian_count,
        "vehicles": vehicle_count,
        "license_plates": plate_count,

        "crowd": crowd_status,

        "vehicle_signal": vehicle_signal,
        "pedestrian_signal": pedestrian_signal,

        "buzzer": buzzer_status

    })


# ---------------- RUN APPLICATION ----------------

if __name__ == "__main__":

    app.run(
        debug=False,
        threaded=True
    )