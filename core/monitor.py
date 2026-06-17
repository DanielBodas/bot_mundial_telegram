from infrastructure.api_client import WorldCupAPIClient
from core.data_models import WorldCupDataService

class WorldCupMonitor:
    def __init__(self, api_client: WorldCupAPIClient, data_service: WorldCupDataService):
        self.client = api_client
        self.data_service = data_service
        self.previous_state = {}

    def check_for_alerts(self) -> list:
        raw_games = self.client.get_raw_games()
        if not raw_games or "games" not in raw_games: return []

        alerts = []
        is_first_run = len(self.previous_state) == 0

        for game in raw_games["games"]:
            g_id = str(game.get("id"))
            h_id, a_id = str(game.get("home_team_id")), str(game.get("away_team_id"))

            h_name = self.data_service.get_team_info(h_id)["name"]
            a_name = self.data_service.get_team_info(a_id)["name"]

            h_score, a_score = int(game.get("home_score", 0)), int(game.get("away_score", 0))
            time_elapsed = game.get("time_elapsed", "")
            finished = str(game.get("finished", "FALSE")).upper() == "TRUE"

            current_state = {"home_score": h_score, "away_score": a_score, "time_elapsed": time_elapsed, "finished": finished}

            if is_first_run:
                self.previous_state[g_id] = current_state
                continue

            old_state = self.previous_state.get(g_id)
            if old_state:
                if old_state["time_elapsed"] == "" and time_elapsed != "" and not finished:
                    alerts.append(f"🏁 **¡HA EMPEZADO EL PARTIDO!**\n🏆 Fase: Grupo {game.get('group')}\n⚽ {h_name} vs {a_name}")
                elif h_score > old_state["home_score"]:
                    alerts.append(f"⚽ **¡GOOOOOL DE {h_name.upper()}!** 💥\n\n🔥 {h_name} {h_score} - {a_score} {a_name}")
                elif a_score > old_state["away_score"]:
                    alerts.append(f"⚽ **¡GOOOOOL DE {a_name.upper()}!** 💥\n\n🔥 {h_name} {h_score} - {a_score} {a_name}")
                if not old_state["finished"] and finished:
                    alerts.append(f"🛑 **¡PARTIDO FINALIZADO!**\n\n🏁 {h_name} {h_score} - {a_score} {a_name}")

            self.previous_state[g_id] = current_state
        return alerts