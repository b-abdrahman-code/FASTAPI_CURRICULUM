import time
import logging
from fastapi import FastAPI, BackgroundTasks
from pydantic import BaseModel

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI()

# Simulate sending an email (would use smtplib or sendgrid in real app)
def send_welcome_email(email: str, name: str):
    logger.info(f"Sending welcome email to {email}...")
    time.sleep(2)  # Simulate slow email sending
    logger.info(f"Email sent to {email}!")

def log_activity(user_id: int, action: str):
    logger.info(f"[AUDIT] User {user_id} performed: {action}")

class RegisterData(BaseModel):
    name: str
    email: str

@app.post("/register", status_code=201)
def register(data: RegisterData, bg: BackgroundTasks):
    # This responds immediately
    user_id = 42  # Pretend we saved to DB

    # These run after the response is sent
    bg.add_task(send_welcome_email, data.email, data.name)
    bg.add_task(log_activity, user_id, "registration")

    return {
        "message": "Registered successfully!",
        "note": "Welcome email is being sent in the background",
        "user_id": user_id,
    }

@app.post("/notify")
def send_notification(user_id: int, message: str, bg: BackgroundTasks):
    def slow_notification(uid: int, msg: str):
        time.sleep(1)
        logger.info(f"Notification to user {uid}: {msg}")

    bg.add_task(slow_notification, user_id, message)
    return {"status": "queued", "message": "Notification will be sent shortly"}
