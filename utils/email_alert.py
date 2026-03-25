import smtplib
from config import SMTP_PORT, MAIL_USERNAME, MAIL_PASSWORD, MAIL_FROM_ADDRESS, PIPELINE_NAME,SMTP_HOST,MAIL_TO_ADDRESS
from logger import get_logger
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

logger = get_logger()
def send_alert(error_message):
    msg = MIMEMultipart()
    msg["From"] = MAIL_FROM_ADDRESS
    msg["To"] = MAIL_TO_ADDRESS
    msg["Subject"] = f"[CRITICAL] {PIPELINE_NAME} Failed"
    body = f"Pipeline failed with error:\n\n{error_message}\n\nCheck logs/pipeline.log"
    msg.attach(MIMEText(body, "plain", "utf-8"))
    
    try:
        with smtplib.SMTP(SMTP_HOST,SMTP_PORT) as server:
            server.starttls()
            server.login(MAIL_USERNAME,MAIL_PASSWORD)
            server.sendmail(MAIL_FROM_ADDRESS,MAIL_TO_ADDRESS,msg.as_string())
            logger.info("sent the email")
    except Exception as e:       
        logger.error(f"Failed to send alert email: {e}")
        
        
    