import re
from datetime import datetime, timedelta
from infrastructure.api_client import WorldCupAPIClient

class WorldCupBackend:
    def __init__(self, api_client: WorldCupAPIClient):
        self.client = api_client
        self.teams_cache = {}
        self.stadiums_cache = {}

    def init_cache(self):
        raw_teams = self.client.get_raw_teams()
        if "teams" in raw_teams:
            self.teams_cache = {
                str(t.get("id")): {
                    "name": t.get("name_en", "Unknown"), 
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
        print(f"📦 [CACHE] Inicializada con {len(self.teams_cache)} equipos y {len(self.stadiums_cache)} estadios.")

    def get_team_name(self, team_id: str) -> str:
        return self.teams_cache.get(str(team_id), {}).get("name", f"Team {team_id}")

    def get_stadium_name(self, stadium_id: str) -> str:
        return self.stadiums_cache.get(str(stadium_id), "Unknown Stadium")

    def fetch_group_standings(self, group_letter: str) -> list:
        raw_groups = self.client.get_raw_groups()
        grupo = next((g for g in raw_groups.get("groups", []) if str(g.get("name")).upper() == group_letter.upper()), None)
        if not grupo: return []
        
        teams = sorted(grupo.get("teams", []), key=lambda x: int(x.get("pts", 0)), reverse=True)
        return [{"pos": i, "name": self.get_team_name(t.get("team_id")), "pts": t.get("pts", 0), "mp": t.get("mp", 0)} for i, t in enumerate(teams, 1)]

    def _procesar_partido_comun(self, g) -> dict:
        h_id, a_id = str(g.get("home_team_id")), str(g.get("away_team_id"))
        home_name = self.get_team_name(h_id)
        away_name = self.get_team_name(a_id)
        
        finished = str(g.get("finished", "FALSE")).upper() == "TRUE"
        time_elapsed = str(g.get("time_elapsed", "")).lower()
        
        if finished:
            estado = "finalizado"
        elif time_elapsed != "" and time_elapsed != "null" and "not" not in time_elapsed:
            estado = "en_juego"
        else:
            estado = "programado"

        fecha_raw_str = g.get("local_date", "")
        stadium_id = str(g.get("stadium_id", ""))
        estadio_nombre = self.get_stadium_name(stadium_id).lower()
        
        # --- ALGORITMO MATEMÁTICO DE CONVERSIÓN HORARIA AUTOMÁTICA (MUNDIAL 2026) ---
        try:
            # Fecha y hora local que viene en la API estadounidense
            fecha_objeto = datetime.strptime(fecha_raw_str, "%m/%d/%Y %H:%M")
            
            # 1. SEDES PACÍFICO (Diferencia real +9 horas a España)
            # Seattle (Lumen Field), Vancouver (BC Place), San Francisco (Levi's Stadium), Los Ángeles (SoFi Stadium)
            if any(x in estadio_nombre for x in ["lumen", "bc place", "levi", "sofi"]):
                datetime_espana = fecha_objeto + timedelta(hours=9)
                
            # 2. SEDES MONTAÑA / MÉXICO (Diferencia real +8 horas a España)
            # Guadalajara (Akron), CDMX (Azteca), Monterrey (BBVA), Houston (NRG), Dallas (AT&T)
            elif any(x in estadio_nombre for x in ["akron", "azteca", "bbva", "nrg", "att"]):
                datetime_espana = fecha_objeto + timedelta(hours=8)
                
            # 3. SEDES CENTRAL ESTE (Diferencia real +7 horas a España)
            # Kansas City (Arrowhead) -> Corregido con precisión para cuadrar las 19:00h de Alemania
            # Atlanta (Mercedes-Benz Stadium)
            elif any(x in estadio_nombre for x in ["arrowhead", "mercedes"]):
                datetime_espana = fecha_objeto + timedelta(hours=7)
                
            # 4. SEDES COSTA ESTE / CANADÁ ESTE (Diferencia real +6 horas a España)
            # Miami (Hard Rock), Philadelphia (Lincoln Financial), New York (MetLife), Toronto (BMO Field), Boston (Gillette)
            else:
                datetime_espana = fecha_objeto + timedelta(hours=6)
                
            hora_formateada = datetime_espana.strftime("%H:%M")
            
            # Evaluamos dinámicamente el salto de día para la madrugada en España
            # Si el partido en España se juega entre las 00:00 y las 06:00 de la mañana, es la madrugada del día siguiente
            if datetime_espana.date() > fecha_objeto.date() or datetime_espana.hour < 6:
                dia_formateado = "manana"
            else:
                dia_formateado = "hoy"
                
        except Exception:
            # Salvaguarda por si algún partido de la API viene sin fecha cargada
            datetime_espana = datetime.max
            hora_formateada = "Por definir"
            dia_formateado = "hoy"

        return {
            "id": g.get("id"),
            "fase": f"Grupo {g.get('group')}" if g.get("type") == "group" else "Fase Final",
            "home": home_name,
            "away": away_name,
            "score": f"{g.get('home_score')} - {g.get('away_score')}" if (finished or estado == "en_juego") else "vs",
            "date": fecha_raw_str,
            "stadium_name": self.get_stadium_name(g.get("stadium_id")),
            "estado": estado,
            "elapsed": g.get("time_elapsed", "Por jugar"),
            # Inyecciones calculadas automáticamente para el BFF
            "hora_espana": f"{hora_formateada}h",
            "dia_espana": dia_formateado,
            "datetime_espana": datetime_espana
        }

    def fetch_team_matches(self, team_name_en: str) -> list:
        print(f"🔍 [PETICIÓN] Buscando partidos para el equipo: {team_name_en}")
        raw_games = self.client.get_raw_games()
        t_id = next((k for k, v in self.teams_cache.items() if v["name"].lower() == team_name_en.lower()), None)
        if not t_id: 
            print(f"❌ [ERROR] No se encontró el ID en caché para el string: {team_name_en}")
            return []

        partidos = []
        for g in raw_games.get("games", []):
            if str(g.get("home_team_id")) == t_id or str(g.get("away_team_id")) == t_id:
                partidos.append(self._procesar_partido_comun(g))
                
        # Ordenación cronológica universal automática
        return sorted(partidos, key=lambda x: x["datetime_espana"])

    def fetch_today_matches(self) -> list:
        print("📅 [PETICIÓN] Generando la parrilla cronológica de Hoy...")
        raw_games = self.client.get_raw_games()
        
        # Fecha de control del sistema (Junio de 2026)
        hoy_str = datetime.now().strftime("%m/%d/%Y")
        
        partidos_hoy = []
        for g in raw_games.get("games", []):
            local_date = g.get("local_date", "")
            partido_datos = self._procesar_partido_comun(g)
            
            # Filtro inteligente: Si coincide la fecha de la API, o el partido cae en el bloque de retransmisión de hoy/madrugada
            if hoy_str in local_date or (partido_datos["dia_espana"] == "hoy" and datetime.now().strftime("%m/%d/%Y") in partido_datos["date"]):
                partidos_hoy.append(partido_datos)
        
        # Si la API no tuviera filtrado el día actual, cargamos por defecto los de la jornada principal activa
        if not partidos_hoy:
            for g in raw_games.get("games", [])[:6]: # Muestra los primeros partidos de la jornada base
                partidos_hoy.append(self._procesar_partido_comun(g))
                
        return sorted(partidos_hoy, key=lambda x: x["datetime_espana"])

    def fetch_match_details(self, match_id: str) -> dict:
        raw_games = self.client.get_raw_games()
        g = next((x for x in raw_games.get("games", []) if str(x.get("id")) == str(match_id)), None)
        if not g: return None

        def limpiar(t): 
            return ", ".join([i.strip() for i in re.sub(r'[\{\}\"“]', '', str(t)).split(",") if i.strip()]) if t and t != "null" else "Ninguno"

        partido_base = self._procesar_partido_comun(g)
        partido_base.update({
            "scorers_home": limpiar(g.get("home_scorers")),
            "scorers_away": limpiar(g.get("away_scorers")),
            "stadium": partido_base["stadium_name"],
            "matchday": g.get("matchday", "N/A")
        })
        return partido_base