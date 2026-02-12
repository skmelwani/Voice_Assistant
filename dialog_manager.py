# dialog_manager.py

from datetime import datetime, time
from weather_api import get_forecast
from calendar_api import (
    create_event,
    list_events,
    delete_event,
    update_event
)


class DialogManager:

    # - Supports Weather + Calendar
    # - Fills title → location → date for CREATE_EVENT:    
    # - Filling missing city Slot for GET_WEATHER
    # - Works with single-word follow-up answers


    def __init__(self):

        self.last_weather_place = None
        self.last_created_event_id = None

        # Slot filling memory
        self.pending_intent = None
        self.pending_slot = None
        self.pending_slots = {}

    # ---------------- MAIN ENTRY ----------------

    def handle(self, nlu_result: dict) -> str:

        intent = nlu_result.get("intent", "UNKNOWN")
        slots = nlu_result.get("slots", {}) or {}

        # Follow-up answers
        if intent == "FOLLOW_UP" and self.pending_intent is not None:
            return self._handle_pending(slots)

        # Pending slot filling
        if self.pending_intent is not None:
            return self._handle_pending(slots)

        # WEATHER
        if intent == "GET_WEATHER":
            return self.handle_weather(slots)

        # CALENDAR
        if intent == "CREATE_EVENT":
            return self.handle_create_event(slots)

        if intent == "LIST_EVENTS":
            return self.handle_list_events()

        if intent == "DELETE_EVENT":
            return self.handle_delete_event(slots)

        if intent == "DELETE_PREVIOUS_EVENT":
            return self.handle_delete_previous()

        if intent == "GET_NEXT_EVENT":
            return self.handle_next_event()
        

        if intent == "UPDATE_EVENT_LOCATION":
            return self.handle_update_location(slots)
        
        return "Sorry, I did not understand that."

    # ---------------- WEATHER ----------------

    def handle_weather(self, slots: dict) -> str:

        place = slots.get("place") or self.last_weather_place
        date = slots.get("date")

        # Ask for missing city
        if not place:
            self.pending_intent = "GET_WEATHER"
            self.pending_slot = "place"
            return "For which city?"

        if date is None:
            date = datetime.now().date()

        forecast = get_forecast(place)
        self.last_weather_place = place

        day_name = date.strftime("%A").lower()

        for day in forecast.get("forecast", []):
            if day.get("day") == day_name:
                weather = day.get("weather")
                return (
                    f"The weather in {place} on {day_name} will be {weather}, "
                    f"with temperatures between {day['temperature']['min']} "
                    f"and {day['temperature']['max']} degrees."
                )

        return "I could not find the weather for that day."

    # ---------------- CREATE EVENT ----------------

    def handle_create_event(self, slots: dict) -> str:

        title = slots.get("title")
        location = slots.get("location")
        date = slots.get("date")

        # Ask Title
        if not title:
            self.pending_intent = "CREATE_EVENT"
            self.pending_slot = "title"
            self.pending_slots = {}
            return "What is the title of the event?"

        # Ask Location
        if not location:
            self.pending_intent = "CREATE_EVENT"
            self.pending_slot = "location"
            self.pending_slots = {"title": title}
            return "Where will it take place?"

        # Ask Date
        if date is None:
            self.pending_intent = "CREATE_EVENT"
            self.pending_slot = "date"
            self.pending_slots = {"title": title, "location": location}
            return "When should I schedule it?"

        # Now → Create event
        start_iso, end_iso = self._default_event_times_for_date(date)

        event = create_event(
            title=title,
            description="Created by voice assistant",
            start_time=start_iso,
            end_time=end_iso,
            location=location
        )

        self.last_created_event_id = event.get("id")

        return (
            f"Event created successfully!\n"
            f"Title: {title}\n"
            f"Location: {location}\n"
            f"Time: {start_iso}"
        )
    # ---------------- UPDATE EVENT LOCATION ----------------

    def handle_update_location(self, slots: dict) -> str:

        event_id = slots.get("event_id")

        if not event_id:
            return "Please tell me the event ID."

        # Ask user for new location
        self.pending_intent = "UPDATE_EVENT_LOCATION"
        self.pending_slot = "location"
        self.pending_slots = {"event_id": event_id}

        return f"What is the new location for event {event_id}?"
    
    # ---------------- FOLLOW-UP HANDLING ----------------

    def _handle_pending(self, slots: dict) -> str:

        user_text = slots.get("raw_text")
        date = slots.get("date")

        # WEATHER follow-up City
        if self.pending_intent == "GET_WEATHER":
            place = user_text
            self.pending_intent = None
            self.pending_slot = None
            return self.handle_weather({"place": place})

        # EVENT follow-up slot filling
        if self.pending_intent == "CREATE_EVENT":

            # Fill title
            if self.pending_slot == "title":
                self.pending_slots["title"] = user_text

            # Fill location
            elif self.pending_slot == "location":
                self.pending_slots["location"] = user_text

            # Fill date
            elif self.pending_slot == "date":
                if date is None:
                    return "Please tell me the day again, like Friday or tomorrow."
                self.pending_slots["date"] = date

            # Reset pending state
            self.pending_slot = None
            self.pending_intent = None

            
            return self.handle_create_event(self.pending_slots)

        # UPDATE LOCATION follow-up
        if self.pending_intent == "UPDATE_EVENT_LOCATION":

            event_id = self.pending_slots["event_id"]
            new_location = user_text

            update_event(event_id, location=new_location)

            self.pending_intent = None
            self.pending_slot = None
            self.pending_slots = {}

            return f"Event {event_id} location updated to {new_location}."


        self.pending_intent = None
        self.pending_slot = None
        return "Let's try again."

    # ---------------- LIST EVENTS ----------------

    def handle_list_events(self) -> str:

        events = list_events()
        if not events:
            return "You have no events."

        return self._format_events(events)

    # ---------------- NEXT EVENT ----------------

    def handle_next_event(self) -> str:

        events = list_events()

        if not events:
            return "You have no upcoming events."

        event = events[0]

        return (
            f"Your next event is:\n"
            f"{event.get('title')} at {event.get('location')}\n"
            f"Time: {event.get('start_time')}"
        )

    # ---------------- DELETE EVENT ----------------

    def handle_delete_event(self, slots: dict) -> str:

        event_id = slots.get("event_id")

        if not event_id:
            return "Please tell me the event ID."

        delete_event(event_id)
        return f"Event {event_id} has been deleted."

    # ---------------- DELETE PREVIOUS EVENT ----------------

    def handle_delete_previous(self) -> str:

        if not self.last_created_event_id:
            return "I am not usre which previous event is."

        delete_event(self.last_created_event_id)

        deleted_id = self.last_created_event_id
        self.last_created_event_id = None

        return f"The previous event (ID {deleted_id}) has been deleted."

    # ---------------- HELPERS ----------------

    def _default_event_times_for_date(self, d):

        start_dt = datetime.combine(d, time(10, 0))
        end_dt = datetime.combine(d, time(11, 0))

        return (
            start_dt.isoformat(timespec="minutes"),
            end_dt.isoformat(timespec="minutes")
        )

    def _format_events(self, events):

        lines = ["Here are your events:\n"]

        for e in events:
            lines.append(
                f"ID {e.get('id')}\n"
                f"   Title: {e.get('title')}\n"
                f"   Time: {e.get('start_time')}"
                f"   Location: {e.get('location')}\n"
            )

        return "\n".join(lines)
