import time
from typing import Dict, List, Tuple

import requests

from src.base import APIClient


class NominatimClient(APIClient):
    """
    Класс для работы с API Nominatim (географические координаты стран).
    Наследуется от APIClient и реализует методы get_data и _parse_response
    """

    def __init__(self):
        self.base_url = "https://nominatim.openstreetmap.org/search"
        self.request_delay = 1

    def get_data(self, country_name: str):
        """Получение boundingbox страны по названию, возвращает словарь с координатами"""
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        }

        params = {"q": country_name, "format": "json", "limit": 1}

        time.sleep(self.request_delay)

        try:
            response = requests.get(
                self.base_url, params=params, headers=headers, timeout=10
            )
            return self._parse_response(response)

        except requests.exceptions.RequestException as e:
            print(f"ошибка запроса к nominatim: {e}")
            return None

    def _parse_response(self, response):
        """Преобразование ответа от Nominatim в словарь с координатами"""
        if response.status_code != 200:
            print(f"Ошибка HTTP: {response.status_code}")
            return None

        data = response.json()
        if not data:
            print("Нет данных в ответе")
            return None

        boundingbox = data[0].get("boundingbox")
        if not boundingbox or len(boundingbox) != 4:
            print("Нет boundingbox в ответе")
            return None

        return {
            "min_latitude": float(boundingbox[0]),
            "max_latitude": float(boundingbox[1]),
            "min_longitude": float(boundingbox[2]),
            "max_longitude": float(boundingbox[3]),
            "display_name": data[0].get("display_name", ""),
        }

    def get_countries_data(self, countries: List[Tuple[str, str]]) -> List[Dict]:
        """Метод для получения данных по списку стран"""
        results = []

        for country_name, country_code in countries:
            print(f"Обработка страны: {country_name}")
            bbox = self.get_data(country_name)

            if bbox:
                results.append(
                    {
                        "country_name": country_name,
                        "country_code": country_code,
                        "min_latitude": bbox["min_latitude"],
                        "max_latitude": bbox["max_latitude"],
                        "min_longitude": bbox["min_longitude"],
                        "max_longitude": bbox["max_longitude"],
                    }
                )
        return results
