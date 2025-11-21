🚨 AI-Based Emergency Responder
Project Goal:
A computer vision-powered emergency response system designed to detect road accidents in real time from CCTV/video feeds and trigger instant, automated alerts (SMS, email) with GPS location to the appropriate contacts, reducing response time and enabling faster rescue operations.

🌟 Key Features
| Area	             |                                                         Features                                                         |
-------------------------------------------------------------------------------------------------------------------------------------------------
| Accident Detection |	Real-time accident detection using a deep learning model (YOLOv8/ResNet/CNN) on live CCTV or video streams.             |
| Alert Automation   |	Instant automated alerts via SMS (Twilio) and email (SMTP), both containing precise GPS location of the accident scene. |
| Multi-Source Input |	Supports CCTV/IP camera (RTSP), local webcam, or video file as input for flexibility in deployment and demo scenarios.  |
| Incident Evidence  |	Captures and saves annotated frames or short video clips with timestamps and accident metadata for review and audits.   |
| Smart Filtering    |	Customizable detection confidence thresholds and minimum frame count to reduce false positives and enhance reliability. |

🛠️ Tech Stack

| Component             |	     Technology / Tools          |                              Details                                              |
--------------------------------------------------------------------------------------------------------------------------------------------------
| Programming Language  | Python                           | Core programming, scripting, and integration.                                       |
| Deep Learning	        | YOLOv8, PyTorch                  | Powerful accident detection using pretrained or custom-trained models.              |
| Video Processing      |	OpenCV                           | For reading video streams, frame capture, annotation, and evidence storage.       |
| Alerts/Automation     | Twilio (SMS), SMTP (Email)       | Sends real-time notifications with GPS data to responders/authorities.              |
| Web Framework/API     |	FastAPI / Flask (Optional)       | RESTful endpoints for extensibility or integration with third-party systems.      |
| Other Integrations	  |Webhooks, Custom APIs (Optional)	 | For plug-in functionality with external emergency management or dispatch systems. |

⚙️ How To Run
1. Clone & Install Dependencies
    git clone https://github.com/codevansh/ai-based-accident-detector.git
    cd ai-emergency-responder
   
2. Install Python Dependencies
    pip install -r requirements.txt
   
3. Configure Environment
    Create a .env file in the root directory to store key configuration:
   

| Variable           |    Description                            |  Example                               |
-----------------------------------------------------------------------------------------------------------
| TWILIO_SID	       |  Twilio Account SID	                     | ACxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx |
| TWILIO_TOKEN	     | Twilio Auth Token	                       | your_auth_token                      |
| TWILIO_FROM_NUMBER | SMS sender number (Twilio verified)	     | +1234567890                            |
| ALERT_EMAIL	       |  Sender email address for accident alerts | notify@example.com                   |
| ALERT_EMAIL_PASS	 | Password/App Key for sender email	       | your_email_password                  |
| RECIPIENT_EMAIL	   | Emergency contact/recipient	             | emergency@example.com              |

Run the System
   python main.py

🗺️ Project Structure
text
├── incidents/              
├── templates/              
├── uploads/          
├── .gitignore             
├── accident_detection_system.py              
├── app.py             
├── bus.jpg             
├── requirements.txt              
├── test_video.mp4            
├── test_video_detector.py          
├── yolov8n.pt
└── README.md


📦 Sample Alerts (SMS/Email)

SMS:
<img width="292" height="626" alt="image" src="https://github.com/user-attachments/assets/bf60681d-6d4c-434a-ada7-6b81216ef8a1" />

Email:
<img width="973" height="228" alt="image" src="https://github.com/user-attachments/assets/bcc938d8-186c-4c1b-92ab-4dfbc7127953" />

👨‍💻 Author: Vansh Mehta
Project Repo: https://github.com/codevansh/ai-based-accident-detector.git

