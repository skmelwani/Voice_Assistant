# nlu.py

from datetime import datetime, timedelta
import re

WEEKDAYS = ["monday", "tuesday", "wednesday",
            "thursday", "friday", "saturday", "sunday"]

## Also, usually mistakes in transcribing
NUMBER_WORDS = {
    "one": 1, "two": 2, "to": 2, "three": 3,
    "four": 4, "for": 4, "five": 5, "six": 6,
    "seven": 7, "eight": 8, "nine": 9,
    "ten": 10
}


# ---------------- DATE EXTRACTION ----------------

def extract_event_id(text):
  
    # Extract event ID from spoken text: - event 3


    # Case 1: digit
    match = re.search(r"event (\d+)", text)
    if match:
        return int(match.group(1))

    # Case 2: word number
    for word, number in NUMBER_WORDS.items():
        if f"event {word}" in text:
            return number

    return None


def extract_date(text):

    text = text.lower()

    if "today" in text:
        return datetime.now().date()

    if "tomorrow" in text:
        return datetime.now().date() + timedelta(days=1)

    for i, day in enumerate(WEEKDAYS):
        if day in text:
            today = datetime.now().date()
            days_ahead = (i - today.weekday()) % 7
            return today + timedelta(days=days_ahead)

    return None


def extract_place(text):
    if "in " in text:
        return text.split("in ")[-1].strip()
    return None


# ---------------- MAIN PARSER ----------------

def parse(text):

    text = text.lower().strip()
    date = extract_date(text)

    # WEATHER
    if "weather" in text or "temperature" in text:
        return {
            "intent": "GET_WEATHER",
            "slots": {
                "place": extract_place(text),
                "date": date
            }
        }

    # CREATE EVENT
    if any(word in text for word in ["add", "create", "schedule"]):
        return {
            "intent": "CREATE_EVENT",
            "slots": {
                "title": None,
                "location": None,
                "date": date
            }
        }
        
    # ---------------- UPDATE EVENT LOCATION ----------------
    if "location" in text and ("change" in text or "update" in text):

        event_id = extract_event_id(text)

        if event_id is not None:
            return {
                "intent": "UPDATE_EVENT_LOCATION",
                "slots": {"event_id": event_id}
            }

    # LIST EVENTS
    if "list" in text and "event" in text:
        return {"intent": "LIST_EVENTS", "slots": {}}

    # NEXT EVENT
    if "next" in text and ("event" in text or "appointment" in text):
        return {"intent": "GET_NEXT_EVENT", "slots": {}}

    # DELETE PREVIOUS
    if "delete" in text and ("previous" in text or "last" in text):
        return {"intent": "DELETE_PREVIOUS_EVENT", "slots": {}}

    # DELETE EVENT BY ID
    # ---------------- DELETE EVENT ----------------
    if "delete" in text and "event" in text:

        event_id = extract_event_id(text)

        if event_id is not None:
            return {
                "intent": "DELETE_EVENT",
                "slots": {"event_id": event_id}
            }

    # FOLLOW-UP ANSWER
    return {
        "intent": "FOLLOW_UP",
        "slots": {
            "raw_text": text,
            "date": date
        }
    }
