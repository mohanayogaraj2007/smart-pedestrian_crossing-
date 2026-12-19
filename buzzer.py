import winsound

def buzzer_alert(pedestrian_count):

    if pedestrian_count == 0:
        print("BUZZER OFF")

    elif pedestrian_count <= 2:
        print("BUZZER ON - NORMAL ALERT")
        winsound.Beep(1000, 5000)

    else:
        print("BUZZER ON - CROWD PRIORITY")
        winsound.Beep(1500, 5000)
        import winsound

def buzzer_alert(pedestrian_count):

    if pedestrian_count == 0:
        print("BUZZER OFF")

    elif pedestrian_count <= 4:
        print("BUZZER ON - NORMAL ALERT")
        winsound.Beep(1000, 5000)

    else:
        print("BUZZER ON - CROWD PRIORITY")
        winsound.Beep(1500, 5000)