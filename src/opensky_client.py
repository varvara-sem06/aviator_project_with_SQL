import time
from datetime import datetime
from typing import Dict, List

import requests

from src.base import APIClient


class OpenSkyClient(APIClient):
    """Получение данных о самолетах в заданном прямоугольнике координат"""

    def __init__(self):
        self.base_url = "https://opensky-network.org/api/states/all"
        self.request_delay = 0.5

    def get_data(self, bbox=None):
        params = {}
        if bbox is not None:
            params = {
                "lamin": bbox[0],
                "lamax": bbox[1],
                "lomin": bbox[2],
                "lomax": bbox[3],
            }
        time.sleep(self.request_delay)

        try:
            response = requests.get(self.base_url, params=params, timeout=15)
            return self._parse_response(response)
        except requests.exceptions.RequestException as e:
            print(f"Ошибка запроса к OpenSky: {e}")
        return []

    def _parse_response(self, response):
        if response.status_code != 200:
            return []
        data = response.json()
        states = data.get("states", [])
        return states

    def parse_aircraft_data(self, states: List, country_name: str) -> List[Dict]:
        """Преобразует данные из OpenSky в удобный словарь"""
        aircraft_list = []

        if not states:
            return aircraft_list

        for state in states:
            if not state:
                continue

            is_on_ground = state[8]
            if is_on_ground:
                continue

            velocity = state[9]
            longitude = state[5]
            latitude = state[6]

            aircraft = {
                "icao24": state[0] if state[0] else None,
                "callsign": state[1].strip() if state[1] else None,
                "origin_country": state[2] if state[2] else None,
                "longitude": longitude if longitude is not None else None,
                "latitude": latitude if latitude is not None else None,
                "altitude": state[13] if state[13] is not None else state[7],
                "velocity": velocity if velocity is not None else None,
                "heading": state[10] if state[10] is not None else None,
                "vertical_rate": state[11] if state[11] is not None else None,
                "last_seen": datetime.fromtimestamp(state[4]) if state[4] else None,
                "country_name": country_name,
            }
            if aircraft["icao24"] is None and aircraft["callsign"] is None:
                continue
            aircraft_list.append(aircraft)

        return aircraft_list

    def fetch_aircraft_for_country(self, country_bbox: Dict, country_name: str) -> List[Dict]:
        """Получает и парсит данные о самолётах для конкретной страны"""
        bbox_tuple = (
            country_bbox["min_latitude"],
            country_bbox["max_latitude"],
            country_bbox["min_longitude"],
            country_bbox["max_longitude"],
        )

        states = self.get_data(bbox_tuple)
        aircraft = self.parse_aircraft_data(states, country_name)

        return aircraft
