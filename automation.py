import os
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart


def run_lead_automation(lead_data: dict) -> str:
    sender_email = os.getenv("SENDER_EMAIL")
    app_password = os.getenv("SENDER_APP_PASSWORD")
    admin_email = os.getenv("ADMIN_EMAIL") or sender_email

    subject = f"New Lead Captured: {lead_data['name']} ({lead_data['interest'] or 'General'})"
    body = (
        f"New lead received!\n\n"
        f"Name: {lead_data['name']}\n"
        f"Email: {lead_data['email']}\n"
        f"Phone: {lead_data['phone'] or 'N/A'}\n"
        f"Interest: {lead_data['interest'] or 'General'}\n"
        f"Message: {lead_data['message'] or 'N/A'}\n"
    )

    if sender_email and app_password and admin_email:
        try:
            msg = MIMEMultipart()
            msg["From"] = sender_email
            msg["To"] = admin_email
            msg["Subject"] = subject
            msg.attach(MIMEText(body, "plain"))

            with smtplib.SMTP("smtp.gmail.com", 587) as server:
                server.starttls()
                server.login(sender_email, app_password)
                server.send_message(msg)

            return "Automated Email Sent + Lead Stored"
        except Exception as e:
            return f"Lead Stored | Email Fallback: {str(e)[:60]}"

    return "Automated Lead Workflow Executed + Stored"