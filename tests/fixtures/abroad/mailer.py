import os
import smtplib


def send(to, text):
    with smtplib.SMTP(os.environ["SMTP_HOST"], 587) as s:
        s.sendmail("noreply@example.org", [to], text)
