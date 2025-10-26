# Facial Recognition System for Law Enforcement

This project is a real-time facial recognition system designed to identify known individuals from a live webcam feed. When a person of interest is detected, the system retrieves their details from a PostgreSQL database, updates their "last seen" status with the current location, and automatically sends a WhatsApp alert to a designated phone number.

This system is built with Python and leverages `face_recognition`, `OpenCV`, `psycopg2` for database integration, and `pywhatkit` for alerts.

## Key Features

* **Real-Time Detection:** Uses `OpenCV` to capture the webcam feed and `face_recognition` to identify faces in real-time.
* **Database Integration:** Connects to a PostgreSQL database to fetch details of identified individuals (age, crimes, status) and update their "last seen" information.
* **WhatsApp Alerts:** Automatically sends a formatted WhatsApp message via `pywhatkit` to a designated number when a known criminal is detected.
* **Geolocation:** Uses `geocoder` to find the current latitude and longitude to log the location of the detection.
* **Responsive GUI:** A simple `Tkinter` GUI with a "Start" button that runs the video processing in a separate thread to prevent the UI from freezing.
* **Alert Cooldown:** Includes a 40-second cooldown per person to prevent spamming alerts for the same individual.

## How It Works

1.  **Load Known Faces:** On startup, the script scans the `known_faces` directory. It loads each image, creates a facial encoding, and stores it in memory, using the filename (e.g., "John\_Doe") as the person's name.
2.  **Start Scan:** The user clicks the "Start" button in the GUI.
3.  **Capture Feed:** The system activates the webcam and begins processing video frames in a separate thread.
4.  **Detect & Compare:** For each frame, it detects all faces and compares them against the list of "known" facial encodings.
5.  **On Match:** If a detected face matches a known person:
    a.  It queries the PostgreSQL `criminals` table for that person's details.
    b.  It gets the current GPS location.
    c.  It updates the `last_seen` (timestamp) and `last_location` (GPS coords) for that person in the database.
    d.  It triggers the `send_whatsapp_alert` function.
6.  **Send Alert:** A formatted message with the person's name, crimes, status, and current location is sent via WhatsApp.
7.  **Update GUI:** The Tkinter label is updated in real-time to show "No faces detected," "Unknown person detected," or the details of the matched individual.


A Tkinter window will appear. Click the "Start" button.

A webcam window will open, and the system will begin scanning.

Note on WhatsApp: The first time pywhatkit runs, it will open WhatsApp Web in your browser and may require you to log in by scanning a QR code. The script schedules the message 2 minutes in advance to give you time to do this.
