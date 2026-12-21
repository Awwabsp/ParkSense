
import firebase_admin
from firebase_admin import credentials
from firebase_admin import firestore
import serial
import uuid
import time


# FIREBASE SETUP
if not firebase_admin._apps:
    cred = credentials.Certificate(
        "parksense-459d2-firebase-adminsdk-fbsvc-d6659c0844.json"
    )
    firebase_admin.initialize_app(cred)

db = firestore.client()


# LOCAL DATA
parking_spaces = {}
activities = {}
reservations = {}


# LOAD PARKING SPACES
parking_spaces_docs = db.collection("parking_spaces").stream()

for doc in parking_spaces_docs:
    data = doc.to_dict()

    parking_spaces[doc.id] = {
        "status": data.get("status", "available"),
        "vehicle": data.get("vehicle_id"),
        "time": "N/A"
    }


# LOAD ACTIVITIES
activities_docs = db.collection("activities").stream()

for doc in activities_docs:
    data = doc.to_dict()

    activities[doc.id] = {
        "event": data.get("event"),
        "slot_assigned": data.get("slot_assigned"),
        "timestamp": data.get("timestamp"),
        "vehicle_id": data.get("vehicle_id")
    }


# GET AVAILABLE SPACES
def get_available_spaces():

    available_spaces = []

    spaces = db.collection("parking_spaces").stream()

    for space in spaces:
        data = space.to_dict()
        status = data.get("status", "")

        if status.strip().lower() == "available":
            available_spaces.append(space.id)

    return available_spaces


# SAVE RESERVATIONS
def save_reservations(reservations):

    for reservation_id, reservation_data in reservations.items():

        db.collection("reservations").document(str(reservation_id)).set(
            reservation_data
        )

    print("Reservations saved to Firebase!")


# GET RESERVATIONS
def get_reservations():

    global reservations

    reservations = {}

    reservation_docs = db.collection("reservations").stream()

    for doc in reservation_docs:
        reservations[doc.id] = doc.to_dict()

    return reservations


# SEND RESERVATIONS TO ARDUINO
def send_reservations(arduino, previous_reservations):

    current_reservations = set()

    reservation_docs = db.collection("reservations").stream()

    for doc in reservation_docs:

        data = doc.to_dict()

        if data.get("Status", "").lower() == "confirmed":
            current_reservations.add(data.get("Space ID"))

    for i in range(1, 5):

        slot = f"P0{i}"

        reserved = slot in current_reservations

        if slot not in previous_reservations or previous_reservations[slot] != reserved:

            if reserved:
                arduino.write(f"{slot}|Reserved\n".encode())

            else:
                arduino.write(f"{slot}|Available\n".encode())

            previous_reservations[slot] = reserved

    return previous_reservations


# ARDUINO SERIAL LISTENER
def startArduino():

    arduino = serial.Serial("COM10", 9600, timeout=2)

    time.sleep(2)
    arduino.reset_input_buffer()

    previous_reservations = {}
    previous_sync_time = 0

    while True:

        try:

            # CHECK FIREBASE RESERVATIONS EVERY 2 SECONDS
            if time.time() - previous_sync_time >= 2:

                previous_reservations = send_reservations(
                    arduino,
                    previous_reservations
                )

                previous_sync_time = time.time()


            # READ ARDUINO DATA
            message = arduino.readline().decode().strip()

            if not message:
                continue

            parts = message.split("|")


            # VEHICLE ENTERED EVENT
            if parts[0] == "vehicle_entered":

                if len(parts) < 2:
                    continue

                db.collection("activities").add({
                    "event": parts[0],
                    "slot_assigned": parts[1],
                    "vehicle_id": str(uuid.uuid4()),
                    "timestamp": firestore.SERVER_TIMESTAMP
                })

                activities_docs = db.collection("activities").stream()

                for doc in activities_docs:

                    data = doc.to_dict()

                    activities[doc.id] = {
                        "event": data.get("event"),
                        "slot_assigned": data.get("slot_assigned"),
                        "timestamp": data.get("timestamp"),
                        "vehicle_id": data.get("vehicle_id")
                    }


            # PARKING SPACE STATUS UPDATES
            else:

                # Arduino sends:
                # P01|Available|P02|Occupied|P03|Reserved|P04|Available

                for i in range(0, len(parts) - 1, 2):

                    slot = parts[i]
                    status = parts[i + 1]

                    if slot not in parking_spaces:
                        continue

                    if parking_spaces[slot]["status"] != status:

                        db.collection("parking_spaces").document(slot).update({
                            "status": status
                        })

                        parking_spaces[slot]["status"] = status


        except Exception as e:

            print("Arduino error:", e)
            time.sleep(1)
    