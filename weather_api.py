import requests

BASE_URL = "https://api.responsible-nlp.net/weather.php"

def get_forecast(place: str) -> dict:
    resp = requests.post(BASE_URL, data={"place": place})
    resp.raise_for_status()
    return resp.json()
