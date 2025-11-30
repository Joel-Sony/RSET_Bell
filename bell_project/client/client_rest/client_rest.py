import requests
import json
from config import BUILDING_NAME, SERVER_URL, POLL_INTERVAL, LAST_UPDATED_FILE
from bell_project.client.client_rest.helper import *

last_known_profile = None
last_known_update = None

def load_last_known():
    global last_known_profile, last_known_update
    try:
        with open(LAST_UPDATED_FILE, 'r') as f:
            data = json.load(f)
            last_known_profile = data.get("profile_name")
            last_known_update = data.get("updated_at")
    except FileNotFoundError:
        last_known_profile = None
        last_known_update = None

def save_last_known(profile_name, updated_at):
    with open(LAST_UPDATED_FILE, 'w') as f:
        json.dump({"profile_name": profile_name, "updated_at": updated_at}, f)

def get_building_status():
    url = f"{SERVER_URL}/api/building/{BUILDING_NAME}"
    try:
        res = requests.get(url, timeout=10)
        if res.status_code == 200:
            return res.json()
        print("Error:", res.status_code, res.text)
        return None
    except requests.exceptions.RequestException as e:
        print("Request failed:", e)
        return None

def get_profile_bells(profile_name):
    url = f"{SERVER_URL}/api/profile/{profile_name}"
    try:
        res = requests.get(url, timeout=10)
        if res.status_code == 200:
            return res.json()
        print("Error fetching bells:", res.status_code)
        return None
    except requests.exceptions.RequestException as e:
        print("Bell timings request failed:", e)
        return None