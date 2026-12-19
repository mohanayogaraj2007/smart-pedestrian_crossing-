def get_signal(count):

    if count == 0:
        return "GREEN", "RED", "BUZZER OFF"

    elif count <= 4:
        return "RED", "GREEN", "BUZZER ON"

    else:
        return "RED", "GREEN - CROWD PRIORITY", "BUZZER ON"