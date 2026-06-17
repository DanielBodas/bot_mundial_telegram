import re
from infrastructure.api_client import WorldCupAPIClient

class WorldCupDataService:
    def __init__(self, api_client: WorldCupAPIClient):
        self.client = api_client
        self.teams_cache = {}
        self.stadiums_cache = {}

    def refresh_static_mappings(self):
        raw_teams = self.client.get_raw_teams()
        if "teams" in raw_teams:
            self.teams_cache = {
                str(t.get("id")): {
                    "name": t.get("name_en", "Unknown Team"),
                    "code": t.get("fifa_code", "N/A")
                }
                for t in raw_teams["teams"]
            }

        raw_stadiums = self.client.get_raw_stadiums()
        if "stadiums" in raw_stadiums:
            self.stadiums_cache = {
                str(s.get("id")): s.get("name_en", "Unknown Stadium")
                for s in raw_stadiums["stadiums"]
            }

    def get_team_info(self, team_id: str) -> dict:
        return self.teams_cache.get(str(team_id), {"name": f"Team {team_id}", "code": "N/A"})

    def get_stadium_name(self, stadium_id: str) -> str:
        return self.stadiums_cache.get(str(stadium_id), "Unknown Stadium")

    def _limpiar_goleadores(self, texto_sucio: str) -> str:
        """Limpia formatos extraños de la API como llaves y comillas raras."""
        if not texto_sucio or texto_sucio == "null" or texto_sucio == "None":
            return "Ninguno"
        # Remover llaves, comillas tipográficas y normales
        limpio = re.sub(r'[\{\}\"“”]', '', texto_sucio)
        # Reemplazar comas por saltos o comas limpias con espacio
        elementos = [idx.strip() for idx in limpio.split(",") if idx.strip()]
        return ", ".join(elementos) if elementos else "Ninguno"

    def get_match_statistics(self, match_id: str) -> dict:
        """NUEVA CONSULTA DINÁMICA: Extrae estadísticas detalladas de un partido."""
        raw_games = self.client.get_raw_games()
        if "games" not in raw_games:
            return None

        game = next((g for g in raw_games["games"] if str(g.get("id")) == str(match_id)), None)
        if not game:
            return None

        h_id, a_id = str(game.get("home_team_id")), str(game.get("away_team_id"))
        finished = str(game.get("finished", "FALSE")).upper() == "TRUE"

        return {
            "id": game.get("id"),
            "home_name": self.get_team_info(h_id)["name"],
            "away_name": self.get_team_info(a_id)["name"],
            "score": f"{game.get('home_score')} - {game.get('away_score')}",
            "scorers_home": self._limpiar_goleadores(str(game.get("home_scorers"))),
            "scorers_away": self._limpiar_goleadores(str(game.get("away_scorers"))),
            "stadium": self.get_stadium_name(game.get("stadium_id")),
            "date": game.get("local_date", "N/A"),
            "elapsed": str(game.get("time_elapsed", "Por jugar")).capitalize(),
            "matchday": game.get("matchday", "N/A"),
            "group": game.get("group", "N/A")
        }

    def get_all_groups_standings(self) -> dict:
        raw_groups = self.client.get_raw_groups()
        if not raw_groups or "groups" not in raw_groups:
            return {}

        resultado_grupos = {}
        for grupo in raw_groups["groups"]:
            nombre_grupo = str(grupo.get("name", "Desconocido")).upper()
            teams = grupo.get("teams", [])
            try:
                teams = sorted(teams, key=lambda x: int(x.get("pts", 0)), reverse=True)
            except Exception: pass

            lista_tabla = []
            for pos, t in enumerate(teams, 1):
                t_id = str(t.get("team_id"))
                lista_tabla.append({
                    "pos": pos,
                    "name": self.get_team_info(t_id)["name"],
                    "pts": t.get("pts", 0),
                    "mp": t.get("mp", 0)
                })
            resultado_grupos[nombre_grupo] = lista_tabla
        return resultado_grupos

    def get_matches_by_team(self, team_name_en: str) -> list:
        raw_games = self.client.get_raw_games()
        if "games" not in raw_games: return []

        target_id = next((k for k, v in self.teams_cache.items() if v["name"].lower() == team_name_en.lower()), None)
        if not target_id: return []

        team_matches = []
        for game in raw_games["games"]:
            h_id, a_id = str(game.get("home_team_id")), str(game.get("away_team_id"))

            if h_id == target_id or a_id == target_id:
                finished = str(game.get("finished", "FALSE")).upper() == "TRUE"
                tipo_fase = game.get("type", "group")
                fase = f"Grupo {game.get('group')}" if tipo_fase == "group" else "Fase Final"

                team_matches.append({
                    "id": game.get("id"),
                    "fase": fase,
                    "home_name": self.get_team_info(h_id)["name"],
                    "away_name": self.get_team_info(a_id)["name"],
                    "finished": finished,
                    "score": f"{game.get('home_score')} - {game.get('away_score')}" if finished else "vs",
                    "date": game.get("local_date", "N/A")
                })
        return team_matches