import os
from dotenv import load_dotenv

load_dotenv()

# Configura tu token aquí o mediante variables de entorno
TELEGRAM_TOKEN = os.environ["TELEGRAM_TOKEN"]

URLS = {
    "teams": "https://worldcup26.ir/get/teams",
    "stadiums": "https://worldcup26.ir/get/stadiums",
    "groups": "https://worldcup26.ir/get/groups",
    "games": "https://worldcup26.ir/get/games"
}

API_TIMEOUT = 10
MONITOR_INTERVAL_SECONDS = 30