from ultralytics import YOLO

model = YOLO("best.pt")

results = model.predict(
    source="sample_plate.png",
    show=True,
    conf=0.75
)

print("License plate detection completed!")