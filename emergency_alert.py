from datetime import datetime

def send_emergency_alert():
    time_now = datetime.now().strftime("%d-%m-%Y %H:%M:%S")

    message = f"""
    🚨 ACCIDENT ALERT 🚨

    Possible road accident detected!
    Time: {time_now}

    Please verify the incident
    and contact emergency services if required.
    """

    print(message)
    return message


if __name__ == "__main__":
    send_emergency_alert()