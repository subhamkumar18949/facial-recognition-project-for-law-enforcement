import tkinter as tk
from tkinter import Label, Button
import cv2
import face_recognition
import os
import numpy as np
import threading
import pywhatkit
from datetime import datetime, timedelta
import geocoder
import psycopg2

# PostgreSQL connection details
DB_CONFIG = {
    'dbname': 'criminal_db',
    'user': 'postgres',
    'password': 'Subhamkumar@18949',
    'host': 'localhost',
    'port': '5433'
}

# Load known faces
known_face_encodings = []
known_face_names = []

for filename in os.listdir("known_faces"):
    if filename.endswith(".jpg") or filename.endswith(".png"):
        image = face_recognition.load_image_file(f"known_faces/{filename}")
        encoding = face_recognition.face_encodings(image)
        if encoding:
            known_face_encodings.append(encoding[0])
            
            
            known_face_names.append(os.path.splitext(filename)[0])

# Dictionary to keep track of last alert time for each detected person
last_alert_time = {}

def get_criminal_details(name):
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        cur = conn.cursor()
        cur.execute("SELECT age, crimes, status, last_seen, last_location FROM criminals WHERE name = %s", (name,))
        result = cur.fetchone()
        conn.close()
        return result
    except Exception as e:
        print(f"Database error while fetching: {e}")
        return None

def update_criminal_seen(name, location="Unknown"):
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        cur = conn.cursor()
        cur.execute("UPDATE criminals SET last_seen = CURRENT_TIMESTAMP, last_location = %s WHERE name = %s", (location, name))
        conn.commit()
        conn.close()
    except Exception as e:
        print(f"Database error while updating: {e}")

def get_safe_send_time(wait_seconds=30):
    now = datetime.now()
    # Schedule message 2 minutes ahead to ensure WhatsApp Web loads properly
    send_time = now + timedelta(minutes=2)
    return send_time.hour, send_time.minute

def send_whatsapp_alert(name, details):
    now = datetime.now()

    # Cooldown: 40 seconds gap between alerts per person
    if name in last_alert_time and (now - last_alert_time[name]).total_seconds() < 40:
        return

    try:
        message = (
            f"\n🚨 CRIMINAL DETECTED! 🚨\n"
            f"Name: {name}\n"
            f"Age: {details[0]}\n"
            f"Crimes: {details[1]}\n"
            f"Status: {details[2]}\n"
            f"Last Seen: {details[3]}\n"
            f"Location: {details[4]}"
        )

        hour, minute = get_safe_send_time(wait_seconds=30)
        pywhatkit.sendwhatmsg(
            "+917905931018",  # replace with your target number including country code
            message,
            hour,
            minute,
            wait_time=30,
            tab_close=True
        )
        last_alert_time[name] = now
        print("✅ WhatsApp alert sent")
    except Exception as e:
        print(f"❌ Failed to send WhatsApp message: {e}")

class FaceRecognitionGUI:
    def __init__(self, window):
        self.window = window
        self.window.title("Face Recognition System")
        self.label = Label(window, text="Click 'Start' to begin scanning")
        self.label.pack()

        self.start_button = Button(window, text="Start", command=self.start_recognition)
        self.start_button.pack()

        self.video_label = Label(window)
        self.video_label.pack()

        self.running = False

    def start_recognition(self):
        self.running = True
        threading.Thread(target=self.detect_faces, daemon=True).start()

    def detect_faces(self):
        video_capture = cv2.VideoCapture(0)

        while self.running:
            ret, frame = video_capture.read()
            if not ret:
                break

            small_frame = cv2.resize(frame, (0, 0), fx=0.25, fy=0.25)
            rgb_small_frame = cv2.cvtColor(small_frame, cv2.COLOR_BGR2RGB)

            face_locations = face_recognition.face_locations(rgb_small_frame)
            face_encodings = face_recognition.face_encodings(rgb_small_frame, face_locations)

            display_text = ""

            for face_encoding, face_location in zip(face_encodings, face_locations):
                matches = face_recognition.compare_faces(known_face_encodings, face_encoding)
                name = "Unknown"

                face_distances = face_recognition.face_distance(known_face_encodings, face_encoding)
                best_match_index = np.argmin(face_distances)
                if matches and matches[best_match_index]:
                    name = known_face_names[best_match_index]

                    location = self.get_location()
                    details = get_criminal_details(name)

                    if details:
                        update_criminal_seen(name, location)
                        send_whatsapp_alert(name, (*details[:4], location))

                        info = (
                            f"Name: {name}\n"
                            f"Age: {details[0]}\n"
                            f"Crimes: {details[1]}\n"
                            f"Status: {details[2]}\n"
                            f"Last Seen: {details[3]}\n"
                            f"Location: {location}\n"
                        )
                    else:
                        info = f"Name: {name} (Details not found)\n"
                else:
                    info = "Unknown person detected\n"

                display_text += info + "\n"

            if not face_encodings:
                display_text = "No faces detected"

            self.update_label(display_text)
            self.window.update()

        video_capture.release()

    def get_location(self):
        try:
            g = geocoder.ip('me')
            if g.ok and g.latlng:
                return f"Lat: {g.latlng[0]:.6f}, Lon: {g.latlng[1]:.6f}"
            else:
                return "Unknown"
        except Exception:
            return "Unknown"

    def update_label(self, text):
        # Update tkinter label from main thread safely
        self.label.config(text=text)

if __name__ == "__main__":
    root = tk.Tk()
    app = FaceRecognitionGUI(root)
    root.mainloop()
