import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from itsdangerous import URLSafeTimedSerializer
import config
from urllib.parse import urljoin
from database.db_enum import UserVerified
from database.db_models import User
from database.db_engine import SessionLocal
from celery import Celery


if config.REMOTE_HOST:
    app = Celery(
        'tasks', 
        broker=f"redis://:{config.SUMMARY_REDIS_PASSWORD}@{config.SUMMARY_REDIS_IP_ADDRESS}:{config.SUMMARY_REDIS_PORT}/0", 
        # backend=f"redis://:{config.SUMMARY_REDIS_PASSWORD}@{config.SUMMARY_REDIS_IP_ADDRESS}:{config.SUMMARY_REDIS_PORT}/0"
    )

else:
    app = Celery(
        'tasks', 
        broker=f"redis://{config.SUMMARY_REDIS_IP_ADDRESS}:{config.SUMMARY_REDIS_PORT}/0", 
        # backend=f"redis://{config.SUMMARY_REDIS_IP_ADDRESS}:{config.SUMMARY_REDIS_PORT}/0"
    )


def token_with_url(token):
    return urljoin(config.ADMIN_URL, f"email_verify?token={token}")

def generate_confirmation_token(email):
    serializer = URLSafeTimedSerializer(config.SMTP_SECRET_KEY)
    return serializer.dumps(email, salt=config.SMTP_SALT)

@app.task
def send_verification_email(user_email):
    try:
        db = SessionLocal()
        user = db.query(User).filter(User.email==user_email).first().user_verified
        if user != UserVerified.NOT_VERIFIED:
            return False
        verification_link = token_with_url(generate_confirmation_token(user_email))
        subject = "Welcome to Crux! Please Verify Your Email"
        # HTML email body
        html = f"""
        <html>
        <head>
            <style>
            .button {{
                text-decoration: none;
                background-color: #28a745;
                border: none;
                color: white;
                padding: 12px 24px;
                text-align: center;
                text-decoration: none;
                display: inline-block;
                font-size: 16px;
                margin: 16px 0;
                border-radius: 4px;
            }}
            .container {{
                max-width: 500px;
                margin: auto;
                font-family: Arial, sans-serif;
                border: 1px solid #eee;
                padding: 32px;
                background: #fafafa;
            }}
            </style>
        </head>
        <body>
            <div class="container">
            <h2>Welcome to Crux!</h2>
            <p>Hi there,<br><br>
            Thank you for registering with Crux. To continue, please verify your email address by clicking the button below:</p>
            <a href="{verification_link}" class="button">Verify Email</a>
            <p>If the button above doesn't work, copy and paste this link into your browser:<br>
                <a href="{verification_link}">{verification_link}</a></p>
            <p><br>The link is only valid for 60 minutes.</p>
            <p><br>Best regards,<br>The Crux Team</p>
            </div>
        </body>
        </html>
        """
        msg = MIMEMultipart("alternative")
        msg['Subject'] = subject
        msg['From'] = config.SMTP_USER
        msg['To'] = user_email
        # Attach HTML part
        msg.attach(MIMEText(html, "html"))
        try:
            with smtplib.SMTP_SSL('smtp.gmail.com', 465) as server:
                print(f"Sending Token: {verification_link} for {user_email}")
                server.login(config.SMTP_USER, config.SMTP_PASSWORD)
                server.sendmail(config.SMTP_USER, user_email, msg.as_string())
            return True
        except Exception as e:
            print("[EXCEPTION] send_verification_email ", e)
            return False
    finally:
        db.close()

    

def verification_link(token):
    serializer = URLSafeTimedSerializer(config.SMTP_SECRET_KEY)
    try:
        db = SessionLocal()
        email = serializer.loads(token, salt=config.SMTP_SALT, max_age=config.SMTP_MAX_AGE)
        user = db.query(User).filter(User.email==email).first()
        user.user_verified = UserVerified.VERIFIED
        db.commit()
        return email
    except Exception:
        return False
    finally:
        db.close()
