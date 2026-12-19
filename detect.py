import time

previous_positions = {}
collision_start = {}

def detect_accident(vehicle_boxes):

    global previous_positions, collision_start

    current_time = time.time()
    possible_accident = False
    active_ids = []

    for vehicle_id, box in vehicle_boxes:

        active_ids.append(vehicle_id)

        x1, y1, x2, y2 = box

        center_x = (x1 + x2) // 2
        center_y = (y1 + y2) // 2

        if vehicle_id in previous_positions:

            old_x, old_y = previous_positions[vehicle_id]

            movement = (
                (center_x - old_x) ** 2 +
                (center_y - old_y) ** 2
            ) ** 0.5

            if movement < 3:

                collision_start[vehicle_id] = collision_start.get(
                    vehicle_id, current_time
                )

                if current_time - collision_start[vehicle_id] > 3:
                    possible_accident = True

            else:
                collision_start.pop(vehicle_id, None)

        previous_positions[vehicle_id] = (center_x, center_y)

    # Remove vehicles that are no longer detected
    for vehicle_id in list(previous_positions.keys()):

        if vehicle_id not in active_ids:

            previous_positions.pop(vehicle_id, None)
            collision_start.pop(vehicle_id, None)

    return possible_accident