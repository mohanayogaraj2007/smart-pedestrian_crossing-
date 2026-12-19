import csv
import os
from datetime import datetime

FILE = "challan_records.csv"
DEMO_FINE = 500

def save_violation(vehicle_number):

    if not vehicle_number:
        print("Number plate not detected")
        return

    vehicle_number = vehicle_number.upper().replace(" ", "")

    records = []

    if os.path.exists(FILE):
        with open(FILE, "r", newline="") as f:
            records = list(csv.DictReader(f))

    previous_count = sum(
        1 for row in records
        if row["vehicle_number"] == vehicle_number
    )

    new_record = {
        "vehicle_number": vehicle_number,
        "violation": "RED SIGNAL JUMPING",
        "fine_amount": DEMO_FINE,
        "status": "UNPAID",
        "violation_count": previous_count + 1,
        "date_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }

    file_exists = os.path.exists(FILE)

    with open(FILE, "a", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=new_record.keys())

        if not file_exists:
            writer.writeheader()

        writer.writerow(new_record)

    print("CHALLAN GENERATED")
    print("Vehicle:", vehicle_number)
    print("Demo Fine: Rs.", DEMO_FINE)
    print("Previous violations:", previous_count)
    print("Total violations:", previous_count + 1)
    print("Payment Status: UNPAID")
def show_unpaid_challans():

    if not os.path.exists(FILE):
        print("No challan records found")
        return

    with open(FILE, "r", newline="") as f:
        records = csv.DictReader(f)

        print("\n--- UNPAID CHALLANS ---")

        found = False

        for row in records:
            if row["status"] == "UNPAID":
                found = True
                print("Vehicle:", row["vehicle_number"])
                print("Fine: Rs.", row["fine_amount"])
                print("Violations:", row["violation_count"])
                print("Status:", row["status"])
                print("-------------------")

        if not found:
            print("No unpaid challans")