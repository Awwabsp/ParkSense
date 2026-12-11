import firebase_admin
from firebase_admin import credentials
from firebase_admin import firestore
import serial

# Setup 
cred = credentials.Certificate("parksense-459d2-firebase-adminsdk-fbsvc-41842f3ef6.json")
firebase_admin.initialize_app(cred)
db = firestore.client()
parking_spaces = {}
docs = db.collection("parking_spaces").stream()
for doc in docs:
    data = doc.to_dict()
    parking_spaces[doc.id] = {
        "status": data["status"],
        "vehicle": data["vehicle_id"],
        "time": "N/A"
    }

    print(parking_spaces)

def startArduino():
    arduino = serial.Serial("COM10",9600,timeout=2)
    while True:
        message = arduino.readline().decode().strip()
        if message:
            slot,status = message.split("|")
            db.collection("parking_spaces").document(slot).update({"status":status})
            parking_spaces[slot]["status"] = status

