import requests

BASE_URL = "https://api.responsible-nlp.net/calendar.php"


CALENDAR_ID = 107 # Your unique calendar ID


# ------------- CREATE EVENT -------------

def create_event(title, description, start_time, end_time, location):

    payload = {
        "title": title,
        "description": description,
        "start_time": start_time,
        "end_time": end_time,
        "location": location
    }

    r = requests.post(
        BASE_URL,
        params={"calenderid": CALENDAR_ID},
        json=payload
    )

    r.raise_for_status()
    return r.json()


# ---------------- LIST EVENTS ----------------

def list_events():

    r = requests.get(
        BASE_URL,
        params={"calenderid": CALENDAR_ID}
    )

    r.raise_for_status()
    return r.json()
    

# ---------------- GET SINGLE EVENT ----------------

def get_event(event_id: int):

    r = requests.get(
        BASE_URL,
        params={"calenderid": CALENDAR_ID, "id": event_id}
    )

    r.raise_for_status()
    return r.json()


# ---------------- UPDATE EVENT ----------------

def update_event(event_id: int, **fields):

    r = requests.put(
        BASE_URL,
        params={"calenderid": CALENDAR_ID, "id": event_id},
        json=fields
    )

    r.raise_for_status()
    return r.json()


# ---------------- DELETE EVENT ----------------

def delete_event(event_id: int):

    r = requests.delete(
        BASE_URL,
        params={"calenderid": CALENDAR_ID, "id": event_id}
    )

    r.raise_for_status()
    return r.json()
