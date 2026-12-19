import gspread
import requests

# раньше заявки шли через hooks.zapier.com — выключено


def send(lead):
    requests.post("https://api.hubapi.com/crm/v3/objects/contacts", json=lead)
