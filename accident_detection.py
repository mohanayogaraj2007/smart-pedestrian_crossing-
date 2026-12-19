import time
import math

# Previous vehicle positions
vehicle_history = {}

# Collision alert cooldown
last_alert_time = 0
ALERT_COOLDOWN = 10

# Detection settings
OVERLAP_THRESHOLD = 0.15
SUDDEN_MOVEMENT_THRESHOLD = 20
HISTORY_TIMEOUT = 2


def calculate_iou(box1, box2):

    x1 = max(box1[0], box2[0])
    y1 = max(box1[1], box2[1])

    x2 = min(box1[2], box2[2])
    y2 = min(box1[3], box2[3])

    intersection = max(0, x2 - x1) * max(0, y2 - y1)

    area1 = max(0, box1[2] - box1[0]) * max(0, box1[3] - box1[1])
    area2 = max(0, box2[2] - box2[0]) * max(0, box2[3] - box2[1])

    union = area1 + area2 - intersection

    if union == 0:
        return 0

    return intersection / union


def detect_accident(vehicle_boxes):

    global last_alert_time, vehicle_history

    current_time = time.time()

    collision_detected = False

    current_positions = {}

    # Store current vehicle positions
    for track_id, bbox in vehicle_boxes:

        x1, y1, x2, y2 = bbox

        center_x = (x1 + x2) / 2
        center_y = (y1 + y2) / 2

        current_positions[track_id] = {
            "bbox": bbox,
            "center": (center_x, center_y)
        }

    # Compare every pair of vehicles
    vehicle_ids = list(current_positions.keys())

    for i in range(len(vehicle_ids)):

        for j in range(i + 1, len(vehicle_ids)):

            id1 = vehicle_ids[i]
            id2 = vehicle_ids[j]

            vehicle1 = current_positions[id1]
            vehicle2 = current_positions[id2]

            # Calculate bounding box overlap
            iou = calculate_iou(
                vehicle1["bbox"],
                vehicle2["bbox"]
            )

            # Calculate movement change
            sudden_movement = False

            if id1 in vehicle_history and id2 in vehicle_history:

                old1 = vehicle_history[id1]["center"]
                old2 = vehicle_history[id2]["center"]

                new1 = vehicle1["center"]
                new2 = vehicle2["center"]

                old_distance = math.dist(old1, old2)
                new_distance = math.dist(new1, new2)

                distance_change = abs(old_distance - new_distance)

                if distance_change > SUDDEN_MOVEMENT_THRESHOLD:
                    sudden_movement = True

            # Possible collision condition
            if (
                iou >= OVERLAP_THRESHOLD
                and sudden_movement
            ):
                collision_detected = True

    # Update vehicle history
    vehicle_history = current_positions.copy()

    # Remove repeated alerts
    if collision_detected:

        if current_time - last_alert_time >= ALERT_COOLDOWN:

            last_alert_time = current_time

            print("POSSIBLE COLLISION DETECTED!")

            return True

    return False


if __name__ == "__main__":

    print("Collision Detection Module Ready")