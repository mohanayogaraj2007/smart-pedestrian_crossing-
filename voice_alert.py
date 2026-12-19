import pyttsx3
import threading
def speak_async(signal):
    threading.Thread(
        target=announce_signal,
        args=(signal,),
        daemon=True
    ).start()
engine = pyttsx3.init()
engine.setProperty("rate", 150)
engine.setProperty("volume", 1.0)

def speak_async(signal):
    if signal.startswith("GREEN"):
        message = "Pedestrians, please walk."

    elif signal == "RED":
        message = "Please wait. Do not cross."

    else:
        return

    engine.say(message)
    engine.runAndWait()