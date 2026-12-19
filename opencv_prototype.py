import cv2
from ultralytics import YOLO
import time
import threading

import dashboard

from crowd_priority import get_priority
from traffic_signal import get_signal
from buzzer import buzzer_alert
from number_plate import read_number_plate
from voice_alert import speak_async
from accident_detection import detect_accident


# ==========================================
# LOAD YOLO MODELS
# ==========================================

print("Loading YOLO models...")

model = YOLO("yolov8n.pt")
plate_model = YOLO("plate_detector.pt")

vehicle_classes = [2, 3, 5, 7]


# ==========================================
# OPEN WEBCAM
# ==========================================

cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)

if not cap.isOpened():
    cap = cv2.VideoCapture(0)

if not cap.isOpened():
    print("Camera not connected!")
    exit()

time.sleep(2)

print("Camera connected successfully!")


# ==========================================
# START DASHBOARD SERVER
# ==========================================

def start_dashboard():

    dashboard.app.run(
        host="0.0.0.0",
        port=5000,
        debug=False,
        use_reloader=False
    )


threading.Thread(
    target=start_dashboard,
    daemon=True
).start()

print("Dashboard started")
print("Open: http://127.0.0.1:5000")


# ==========================================
# INITIAL VARIABLES
# ==========================================

previous_signal = None
previous_buzzer = False

accident_alert_active = False
accident_display_until = 0

last_plate_text = "NOT DETECTED"
last_plate_time = 0

last_status_print = 0


# ==========================================
# MAIN PROGRAM
# ==========================================

print("Smart Pedestrian Crossing Started")

try:

    while True:

        ret, frame = cap.read()

        if not ret:
            print("Camera frame not received")
            break

        current_time = time.time()


        # ==================================
        # YOLO OBJECT TRACKING
        # ==================================

        results = model.track(
            frame,
            persist=True,
            tracker="bytetrack.yaml",
            classes=[0, 2, 3, 5, 7],
            conf=0.25,
            verbose=False
        )

        pedestrian_count = 0
        vehicle_count = 0
        vehicle_boxes = []

        for result in results:

            for box in result.boxes:

                class_id = int(box.cls[0])
                confidence = float(box.conf[0])

                if confidence < 0.25:
                    continue

                x1, y1, x2, y2 = map(
                    int, box.xyxy[0]
                )

                if class_id == 0:

                    pedestrian_count += 1
                    label = "Pedestrian"
                    color = (0, 255, 0)

                elif class_id in vehicle_classes:

                    vehicle_count += 1
                    label = "Vehicle"
                    color = (255, 255, 0)

                    if box.id is not None:

                        track_id = int(box.id[0])

                        vehicle_boxes.append(
                            (track_id, (x1, y1, x2, y2))
                        )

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
                    (x1, max(20, y1 - 10)),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.6,
                    color,
                    2
                )


        # ==================================
        # NUMBER PLATE DETECTION
        # ==================================

        plate_results = plate_model.predict(
            frame,
            conf=0.40,
            verbose=False
        )

        for result in plate_results:

            for box in result.boxes:

                px1, py1, px2, py2 = map(
                    int, box.xyxy[0]
                )

                height, width = frame.shape[:2]

                px1 = max(0, px1)
                py1 = max(0, py1)
                px2 = min(width, px2)
                py2 = min(height, py2)

                plate_crop = frame[py1:py2, px1:px2]

                if plate_crop.size == 0:
                    continue

                plate_text = read_number_plate(plate_crop)

                if plate_text:

                    plate_text = str(plate_text).strip()

                    if plate_text:

                        last_plate_text = plate_text
                        last_plate_time = current_time

                        cv2.rectangle(
                            frame,
                            (px1, py1),
                            (px2, py2),
                            (255, 0, 0),
                            2
                        )

                        cv2.putText(
                            frame,
                            plate_text,
                            (px1, max(20, py1 - 10)),
                            cv2.FONT_HERSHEY_SIMPLEX,
                            0.7,
                            (255, 0, 0),
                            2
                        )

                        break

            if last_plate_time == current_time:
                break

        if current_time - last_plate_time > 3:
            last_plate_text = "NOT DETECTED"

        dashboard.dashboard_data["number_plate"] = (
            last_plate_text
        )


        # ==================================
        # COLLISION DETECTION
        # ==================================

        possible_collision = detect_accident(
            vehicle_boxes
        )

        if possible_collision:

            accident_display_until = current_time + 5

            if not accident_alert_active:

                print("POSSIBLE COLLISION DETECTED!")

                accident_alert_active = True

        else:

            accident_alert_active = False

        if current_time < accident_display_until:

            cv2.putText(
                frame,
                "POSSIBLE COLLISION!",
                (25, 110),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.8,
                (0, 0, 255),
                3
            )


        # ==================================
        # CROWD PRIORITY
        # ==================================

        priority = get_priority(
            pedestrian_count
        )


        # ==================================
        # TRAFFIC SIGNAL
        # ==================================

        vehicle_signal, pedestrian_signal, buzzer_status = get_signal(
            pedestrian_count
        )

        buzzer = buzzer_status != "BUZZER OFF"


        # ==================================
        # VOICE ALERT
        # ==================================

        if pedestrian_signal != previous_signal:

            speak_async(str(pedestrian_signal))

            previous_signal = pedestrian_signal


        # ==================================
        # BUZZER ALERT
        # ==================================

        if buzzer and not previous_buzzer:

            buzzer_alert(pedestrian_count)

        previous_buzzer = buzzer


        # ==================================
        # DASHBOARD LIVE DATA
        # ==================================

        dashboard.dashboard_data["pedestrians"] = (
            pedestrian_count
        )

        dashboard.dashboard_data["vehicles"] = (
            vehicle_count
        )

        dashboard.dashboard_data["pedestrian_signal"] = (
            pedestrian_signal
        )

        dashboard.dashboard_data["vehicle_signal"] = (
            vehicle_signal
        )

        dashboard.dashboard_data["priority"] = (
            str(priority)
        )

        dashboard.dashboard_data["buzzer"] = (
            "ON" if buzzer else "OFF"
        )

        dashboard.dashboard_data["collision"] = (
            "POSSIBLE COLLISION"
            if current_time < accident_display_until
            else "SAFE"
        )


        # ==================================
        # DISPLAY INFORMATION ON WEBCAM
        # ==================================

        height, width = frame.shape[:2]

        stop_line_y = int(height * 0.65)

        cv2.line(
            frame,
            (0, stop_line_y),
            (width, stop_line_y),
            (0, 0, 255),
            3
        )

        cv2.putText(
            frame,
            f"Pedestrians: {pedestrian_count}",
            (20, 35),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (255, 255, 255),
            2
        )

        cv2.putText(
            frame,
            f"Vehicles: {vehicle_count}",
            (20, 70),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (255, 255, 255),
            2
        )

        cv2.putText(
            frame,
            f"Priority: {priority}",
            (20, 150),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (0, 255, 255),
            2
        )

        cv2.putText(
            frame,
            f"Vehicle Signal: {vehicle_signal}",
            (20, 185),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.6,
            (0, 255, 0),
            2
        )

        cv2.putText(
            frame,
            f"Pedestrian Signal: {pedestrian_signal}",
            (20, 220),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.6,
            (0, 255, 255),
            2
        )


        # ==================================
        # SEND CAMERA FRAME TO DASHBOARD
        # ==================================

        dashboard.camera_frame = frame.copy()


        # ==================================
        # TERMINAL STATUS
        # ==================================

        if current_time - last_status_print >= 2:

            print("----------------------------")
            print("Pedestrian Count:", pedestrian_count)
            print("Vehicle Count:", vehicle_count)
            print("Tracked Vehicles:", len(vehicle_boxes))
            print("Priority:", priority)
            print("Pedestrian Signal:", pedestrian_signal)
            print("Vehicle Signal:", vehicle_signal)
            print("Buzzer:", buzzer_status)
            print("Collision:", dashboard.dashboard_data["collision"])
            print("----------------------------")

            last_status_print = current_time


        # ==================================
        # SHOW OPENCV WINDOW
        # ==================================

        cv2.imshow(
            "AI Smart Pedestrian Crossing",
            frame
        )

        if cv2.waitKey(1) & 0xFF == ord("q"):
            break


finally:

    cap.release()
    cv2.destroyAllWindows()

    dashboard.camera_frame = None

    print("Prototype Closed")