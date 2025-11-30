import requests
import json
import time
from crontab import CronTab

from config import BUILDING_NAME, SERVER_URL, POLL_INTERVAL, LAST_UPDATED_FILE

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

def create_job(d, time, cron, n, pname):
    if time in ("None", None, ""):
        return

    hour = int(time[0:2])
    minute = int(time[3:5])

    days = [d.get(f"b{n}_d{i}", 0) for i in range(7)]

    if d.get(f'a{n}', 0) == 0:
        cmd = f"(cd /home/pi/bell/bell_project/client; python3 ring.py {d.get(f't{n}', 1)})"
    else:
        cmd = f"(cd /home/pi/bell/bell_project/client; python3 anthem.py {d.get(f't{n}', 1)})"

    job = cron.new(command=cmd, comment=pname)

    daylist = [i for i in range(7) if days[i] == 1]
    if daylist:
        job.dow.on(*daylist)

    job.hour.on(hour)
    job.minute.on(minute)
    job.enable()

def editcron(msg):
    cron = CronTab(user=True)
    cron.remove_all()

    pname = msg["name"]
    for i in range(1, 29):
        time_value = msg.get(f"b{i}")
        create_job(msg, time_value, cron, i, pname)

    cron.write()
    print("Cron updated!")

def main():
    global last_known_profile, last_known_update
    load_last_known()

    while True:
        status = get_building_status()
        if status:
            profile_name = status["profile_name"]
            updated_at = status["updated_at"]

            if profile_name != last_known_profile or updated_at != last_known_update:
                print(f"Profile changed: {profile_name} @ {updated_at}")
                profile_data = get_profile_bells(profile_name)

                if profile_data:
                    editcron(profile_data)
                    last_known_profile = profile_name
                    last_known_update = updated_at
                    save_last_known(profile_name, updated_at)

        time.sleep(POLL_INTERVAL)

if __name__ == "__main__":
    main()
