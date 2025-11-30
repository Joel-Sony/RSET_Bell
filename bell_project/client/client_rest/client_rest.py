import requests
import json
import time
from crontab import CronTab

from config import BUILDING_NAME, SERVER_URL, POLL_INTERVAL, LAST_UPDATED_FILE

# Keep track of last known profile
last_known_profile = None
last_known_update = None

def load_last_known():
    global last_known_profile,last_known_update
    try:
        with open(LAST_UPDATED_FILE,'r') as f:
            data = json.load(f)
            last_known_profile = data.get("profile_name")
            last_known_update = data.get("update_at")
    except FileNotFoundError
        last_known_profile = None
        last_known_update = None

def save_last_known(profile_name,updated_at):
    with open(LAST_UPDATED_FILE, 'w') as f:
        json.dump({"profile_name":profile_name, "updated_at" : updated_at}, f)


def get_building_status():
    url = f"{SERVER_URL}/api/building/{BUILDING_NAME}/status"
    try:
        res = requests.get(url, timeout = 10)
        if res.status_code == 200:
            return res.json()
        else:
            print(f"Error fetching building status for building:{BUILDING_NAME} code:{res.status_code}")
            return None
    except requests.exceptions.RequestException as e:
        print(f" building: {BUILDING_NAME} status server request failed: ",e)
        return None    

def get_profile_bells(profile_name):
    url = f"{SERVER_URL}/api/profile/{profile_name}/bells"
    try:
        res = requests.get(url,timeout = 10)
        if(res.status_code == 200):
            return res.json()
        else:
            print(f"Error fetching bell timings for building: {BUILDING_NAME} code: {res.status_code}")
            return None
    except requests.exceptions.RequestException as e:
        print(f"building:{BUILDING_NAME} bell timings server request failed: ",e)
        return None   
    

