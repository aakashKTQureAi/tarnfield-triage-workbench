import os
import smtplib
import ssl
from email.message import EmailMessage
import httpx
from .db import LOCAL

def mail(recipient:str, subject:str, body:str) -> None:
    """@helper Deliver plain text email via authenticated STARTTLS using environment settings. Local mode never sends."""
    if LOCAL:
        return
    msg=EmailMessage()
    msg["From"]=os.environ["SMTP_USER"]
    msg["To"]=recipient
    msg["Subject"]=subject
    msg.set_content(body)
    with smtplib.SMTP(os.environ["SMTP_HOST"],int(os.getenv("SMTP_PORT","587")),timeout=8) as smtp:
        smtp.starttls(context=ssl.create_default_context())
        smtp.login(os.environ["SMTP_USER"],os.environ["SMTP_PASSWORD"])
        smtp.send_message(msg)

def mobile(recipient:str,body:str,whatsapp:bool=False) -> None:
    """@helper Send one SMS or WhatsApp alert via configured Twilio sender. No local delivery. Raise on provider failure."""
    if LOCAL:
        return
    sid=os.environ["TWILIO_SID"]
    sender=os.environ["WHATSAPP_FROM" if whatsapp else "SMS_FROM"]
    response=httpx.post(f"https://api.twilio.com/2010-04-01/Accounts/{sid}/Messages.json",
             auth=(sid,os.environ["TWILIO_TOKEN"]),timeout=8,
             data={"From":sender,"To":("whatsapp:" if whatsapp else "")+recipient,"Body":body})
    response.raise_for_status()
