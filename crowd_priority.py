def get_priority(pedestrian_count):

    if pedestrian_count == 0:
        return "NO CROWD"

    elif pedestrian_count <= 4:
        return "NORMAL PRIORITY"

    else:
        return "HIGH CROWD PRIORITY"