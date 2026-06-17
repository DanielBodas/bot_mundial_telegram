import requests
import logging
from config.settings import URLS, API_TIMEOUT

class WorldCupAPIClient:
    def __init__(self):
        self.timeout = API_TIMEOUT

    def _fetch(self, key: str) -> dict:
        url = URLS.get(key)
        try:
            response = requests.get(url, timeout=self.timeout)
            if response.status_code == 200:
                return response.json()
            logging.error(f"API Error {response.status_code} en: {key}")
        except Exception as e:
            logging.error(f"Error de conexión con {key}: {e}")
        return {}

    def get_raw_teams(self) -> dict: return self._fetch("teams")
    def get_raw_stadiums(self) -> dict: return self._fetch("stadiums")
    def get_raw_groups(self) -> dict: return self._fetch("groups")
    def get_raw_games(self) -> dict: return self._fetch("games")