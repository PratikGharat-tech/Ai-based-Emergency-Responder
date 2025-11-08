import cv2
from ultralytics import YOLO
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.image import MIMEImage
import time
from twilio.rest import Client
import os
import geocoder

import math
from flask import Flask, render_template, Response, request, redirect, url_for

# --- Configuration ---
# These can be moved to a separate config.py file for better organization
ALERT_COOLDOWN_SECONDS = 60
PROXIMITY_THRESHOLD = 50
RECORD_VIDEO_ON_ALERT = True
RECORDING_SECONDS = 10
# These can be moved to a separate config.py file for better organization

# --- YOLO Model ---
MODEL_PATH = 'yolov8n.pt'

# --- Alerting ---
# Email Configuration
EMAIL_SENDER = os.environ.get('EMAIL_SENDER', 'Your Sender Email ')
EMAIL_PASSWORD = os.environ.get('EMAIL_PASSWORD', 'YOUR EMAIL PASSWORD ')
EMAIL_RECIPIENT = os.environ.get('EMAIL_RECIPIENT', 'RECEIPIENT EMAIL ')

# Twilio Configuration for SMS alerts
TWILIO_ACCOUNT_SID = os.environ.get('TWILIO_ACCOUNT_SID', 'Your Twilio Account SID ')
TWILIO_AUTH_TOKEN = os.environ.get('TWILIO_AUTH_TOKEN', 'Your Twilio Auth Token ')
TWILIO_PHONE_NUMBER = os.environ.get('TWILIO_PHONE_NUMBER', 'Your Twilio Phone Number ')
SMS_RECIPIENT_NUMBER = os.environ.get('SMS_RECIPIENT_NUMBER', 'Your Number ')



# --- Flask App Initialization ---
app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'uploads'

# Ensure upload and incidents directories exist
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
os.makedirs('incidents', exist_ok=True)

# --- Global Variables ---
last_alert_time = 0
video_writer = None
recording_end_time = 0

# Load the YOLO model once
model = YOLO(MODEL_PATH)
class_names = model.names

def get_current_location():
    """Fetches the current GPS coordinates based on IP address."""
    try:
        g = geocoder.ip('me')
        if g.ok:
            print(f"Location found: {g.city}, {g.country} ({g.latlng})")
            return g.latlng[0], g.latlng[1]
    except Exception as e:
        print(f"Could not get location via geocoder: {e}")
    # Fallback to default coordinates if lookup fails
    return (34.0522, -118.2437) # Default: Los Angeles

# --- Alerting Functions (Copied from your script) ---
def send_email_alert(image_path):
    """Sends an email alert with an attached image."""
    # Check if any configuration value is a placeholder or empty.
    if any(not val or val.startswith('your_') for val in [EMAIL_SENDER, EMAIL_PASSWORD, EMAIL_RECIPIENT]):
        print("Email configuration is incomplete. Skipping email alert.")
        return
    else:
        try:
            msg = MIMEMultipart()
            msg['From'] = EMAIL_SENDER
            msg['To'] = EMAIL_RECIPIENT
            msg['Subject'] = "Accident Alert Detected!"

            lat, lon = get_current_location()
            maps_link = f"https://www.google.com/maps?q={lat},{lon}"
            body = f"A potential accident has been detected.\n\nLocation: {maps_link}"
            msg.attach(MIMEText(body, 'plain'))

            with open(image_path, 'rb') as f:
                img_data = f.read()
            image = MIMEImage(img_data, name=os.path.basename(image_path))
            msg.attach(image)

            server = smtplib.SMTP('smtp.gmail.com', 587)
            server.starttls()
            server.login(EMAIL_SENDER, EMAIL_PASSWORD)
            text = msg.as_string()
            server.sendmail(EMAIL_SENDER, EMAIL_RECIPIENT, text)
            server.quit()
            print(f"Email alert sent successfully to {EMAIL_RECIPIENT}")
        except Exception as e:
            print(f"Failed to send email: {e}")

def send_sms_alert():
    """Sends an SMS alert using Twilio."""
    if any(val.startswith('your_') or not val for val in [TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN, TWILIO_PHONE_NUMBER, SMS_RECIPIENT_NUMBER]):
        print("Twilio configuration is incomplete. Skipping SMS alert.")
        return

    try:
        client = Client(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)
        lat, lon = get_current_location()
        maps_link = f"https://www.google.com/maps?q={lat},{lon}"
        body = f"Potential accident detected! View location: {maps_link}"

        message = client.messages.create(
            body=body,
            from_=TWILIO_PHONE_NUMBER,
            to=SMS_RECIPIENT_NUMBER
        )
        print(f"SMS alert sent successfully to {SMS_RECIPIENT_NUMBER}. SID: {message.sid}")
    except Exception as e:
        print(f"Failed to send SMS: {e}")


def check_for_accident(detections, class_names):
    """
    Checks for proximity between persons and vehicles to detect a potential accident.
    """
    persons = []
    vehicles = []
    # More comprehensive list of vehicle types
    vehicle_classes = ['car', 'truck', 'bus', 'motorcycle', 'bicycle']

    for r in detections:
        for box in r.boxes:
            cls_id = int(box.cls[0])
            class_name = class_names[cls_id]
            x1, y1, x2, y2 = box.xyxy[0]
            center_x, center_y = (x1 + x2) / 2, (y1 + y2) / 2

            if class_name == 'person':
                persons.append((center_x, center_y))
            elif class_name in vehicle_classes:
                vehicles.append((center_x, center_y))

    for p_center_x, p_center_y in persons:
        for v_center_x, v_center_y in vehicles:
            distance = math.hypot(p_center_x - v_center_x, p_center_y - v_center_y)
            if distance < PROXIMITY_THRESHOLD:
                return True  # Proximity condition met
    return False

def process_video(video_source):
    """
    Generator function to process video, run detection, and yield frames.
    """
    global last_alert_time, video_writer, recording_end_time
    cap = cv2.VideoCapture(video_source)
    if not cap.isOpened():
        print(f"Error: Could not open video source '{video_source}'")
        return
    
    try:
        while True:
            success, frame = cap.read()
            if not success:
                print("End of video or cannot read frame.")
                break

            # Run YOLO detection
            results = model(frame, verbose=False)
            annotated_frame = results[0].plot()

            # Check for accident conditions
            accident_detected = check_for_accident(results, class_names)

            # Alerting Logic
            current_time = time.time()
            if accident_detected:
                cv2.putText(annotated_frame, "ACCIDENT DETECTED", (50, 50),
                            cv2.FONT_HERSHEY_SIMPLEX, 1.5, (0, 0, 255), 3, cv2.LINE_AA)
                
                if (current_time - last_alert_time > ALERT_COOLDOWN_SECONDS):
                    last_alert_time = current_time
                    print(f"--- ACCIDENT DETECTED! Triggering alerts. ---")
                    
                    timestamp = time.strftime("%Y%m%d-%H%M%S")
                    image_filename = f"incidents/incident_{timestamp}.jpg"
                    cv2.imwrite(image_filename, annotated_frame)
                    print(f"Saved incident snapshot to {image_filename}")

                    # Send alerts in a non-blocking way if possible (e.g., using threads)
                    # For simplicity, we call them directly here.
                    send_email_alert(image_filename)
                    send_sms_alert()

                    # Start video recording if enabled
                    if RECORD_VIDEO_ON_ALERT and video_writer is None:
                        recording_end_time = current_time + RECORDING_SECONDS
                        video_filename = f"incidents/incident_video_{timestamp}.avi"
                        h, w, _ = annotated_frame.shape
                        fourcc = cv2.VideoWriter_fourcc(*'XVID')
                        video_writer = cv2.VideoWriter(video_filename, fourcc, 20.0, (w, h))
                        print(f"Started recording incident video to {video_filename}")
            elif video_writer is not None:
                # Indicate that recording is in progress even if no new accident is detected
                cv2.putText(annotated_frame, "RECORDING", (50, 50),
                            cv2.FONT_HERSHEY_SIMPLEX, 1.5, (0, 165, 255), 3, cv2.LINE_AA)

            # --- Video Recording Logic ---
            if video_writer is not None:
                video_writer.write(annotated_frame)
                if current_time >= recording_end_time:
                    video_writer.release()
                    video_writer = None
                    print("Finished recording incident video.")

            (flag, encodedImage) = cv2.imencode(".jpg", annotated_frame)
            if not flag:
                continue

            # Yield the output frame in the byte format
            yield(b'--frame\r\n' b'Content-Type: image/jpeg\r\n\r\n' + 
                  bytearray(encodedImage) + b'\r\n')
    finally:
        print("Client disconnected or video ended. Releasing video source.")
        if video_writer is not None:
            video_writer.release() # Ensure writer is released on exit
        cap.release()

# --- Flask Routes ---
@app.route('/')
def index():
    """Home page."""
    return render_template('index.html')

@app.route('/video_feed')
def video_feed():
    """Video streaming route."""
    source = request.args.get('source', '0') # Default to webcam '0'
    
    if source == '0':
        video_source = 0 # Webcam
    elif source.startswith('http') or source.startswith('rtsp'):
        video_source = source # CCTV stream
    else:
        video_source = os.path.join(app.config['UPLOAD_FOLDER'], source) # Uploaded file
    return Response(process_video(video_source),
                    mimetype='multipart/x-mixed-replace; boundary=frame')

@app.route('/start_stream', methods=['POST'])
def start_stream():
    """Handle the form submission to start processing."""
    source_type = request.form.get('source_type')
    
    if source_type == 'webcam':
        return redirect(url_for('video_feed', source='0'))
        
    elif source_type == 'cctv':
        cctv_url = request.form.get('cctv_url')
        if cctv_url:
            return redirect(url_for('video_feed', source=cctv_url))
            
    elif source_type == 'upload':
        if 'video_file' not in request.files:
            return redirect(request.url)
        file = request.files['video_file']
        if file.filename == '':
            return redirect(request.url)
        if file:
            filename = file.filename
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(filepath)
            return redirect(url_for('video_feed', source=filename))
            
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=True)