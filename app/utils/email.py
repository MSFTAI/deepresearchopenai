import smtplib
from email.message import EmailMessage
import os

def send_email_report(to_address: str, pdf_path: str):
    smtp_server = os.getenv("SMTP_SERVER")
    smtp_port = int(os.getenv("SMTP_PORT", 587))
    sender_email = os.getenv("EMAIL_SENDER")
    sender_pass = os.getenv("EMAIL_PASSWORD")

    msg = EmailMessage()
    msg["Subject"] = "Your Deep Research Report"
    msg["From"] = sender_email
    msg["To"] = to_address
    msg.set_content("Please find your research report attached.")

    with open(pdf_path, "rb") as f:
        msg.add_attachment(f.read(), maintype="application", subtype="pdf", filename=os.path.basename(pdf_path))

    with smtplib.SMTP(smtp_server, smtp_port) as server:
        server.starttls()
        server.login(sender_email, sender_pass)
        server.send_message(msg)
        print(f"[Email] Report sent to {to_address}")
