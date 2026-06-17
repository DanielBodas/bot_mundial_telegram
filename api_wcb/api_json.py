import requests

URLS = {
    "teams": "https://worldcup26.ir/get/teams",
    "stadiums": "https://worldcup26.ir/get/stadiums",
    "groups": "https://worldcup26.ir/get/groups",
    "games": "https://worldcup26.ir/get/games"
}

def obtener_json(url):
    """Realiza la petición de forma segura y devuelve el JSON."""
    try:
        response = requests.get(url, timeout=10)
        if response.status_code == 200:
            return response.json()
        print(f"Error {response.status_code} al acceder a {url}")
    except Exception as e:
        print(f"Error de conexión: {e}")
    return None

# --- precarga de diccionarios para indexar por ID ---
dict_teams = {}
dict_stadiums = {}

def cargar_mapeos():
    """Carga equipos y estadios en memoria para cruzar los IDs con nombres reales."""
    global dict_teams, dict_stadiums
    
    # Cargar Equipos
    res_teams = obtener_json(URLS["teams"])
    if res_teams and "teams" in res_teams:
        for t in res_teams["teams"]:
            dict_teams[str(t.get("id"))] = {
                "name": t.get("name_en", "Unknown"),
                "code": t.get("fifa_code", "N/A"),
                "flag": t.get("flag", "")
            }
            
    # Cargar Estadios
    res_stadiums = obtener_json(URLS["stadiums"])
    if res_stadiums and "stadiums" in res_stadiums:
        for s in res_stadiums["stadiums"]:
            dict_stadiums[str(s.get("id"))] = s.get("name_en", "Unknown Stadium")

def mostrar_equipos():
    """Muestra la lista de las selecciones clasificadas desde la cache."""
    print(f"\n{'='*90}")
    print(f"{' SELECCIONES CLASIFICADAS ':^90}")
    print(f"{'='*90}")
    print(f"{'ID':<5} | {'País (EN)':<25} | {'Código':<8} | {'Bandera'}")
    print("-" * 90)
    
    for t_id, t_info in dict_teams.items():
        print(f"{t_id:<5} | {t_info['name']:<25} | {t_info['code']:<8} | {t_info['flag']}")

def mostrar_estadios():
    """Muestra los estadios sedes del mundial."""
    print(f"\n{'='*95}")
    print(f"{' ESTADIOS SEDE ':^95}")
    print(f"{'='*95}")
    
    res = obtener_json(URLS["stadiums"])
    if not res or "stadiums" not in res:
        return

    print(f"{'ID':<4} | {'Estadio':<30} | {'Ciudad':<15} | {'País':<15} | {'Capacidad':<10}")
    print("-" * 95)
    
    for s in res["stadiums"]:
        s_id = s.get("id", "N/A")
        name = s.get("name_en", "N/A")
        city = s.get("city_en", "N/A")
        country = s.get("country_en", "N/A")
        capacity = s.get("capacity", "N/A")
        
        if isinstance(capacity, int):
            capacity = f"{capacity:,}"
            
        print(f"{s_id:<4} | {name:<30} | {city:<15} | {country:<15} | {capacity:<10}")

def mostrar_grupos():
    """Muestra los grupos resolviendo los IDs de los equipos en nombres reales."""
    print(f"\n{'='*85}")
    print(f"{' GRUPOS Y POSICIONES ':^85}")
    print(f"{'='*85}")
    
    res = obtener_json(URLS["groups"])
    if not res or "groups" not in res:
        return

    for grupo in res["groups"]:
        nombre_grupo = grupo.get("name", "Desconocido")
        teams = grupo.get("teams", [])
        
        print(f"\n▶ Grupo {nombre_grupo}")
        print(f"  {'Pos':<4} | {'Equipo':<25} | {'PJ':<3} | {'G':<3} | {'E':<3} | {'P':<3} | {'PTS'}")
        print("  " + "-" * 65)
        
        # Ordenamos los equipos por puntos (pts) de mayor a menor de forma preventiva
        try:
            teams = sorted(teams, key=lambda x: int(x.get("pts", 0)), reverse=True)
        except Exception:
            pass

        for pos, t in enumerate(teams, 1):
            t_id = str(t.get("team_id"))
            # Buscamos el nombre real usando el ID precargado
            team_name = dict_teams.get(t_id, {}).get("name", f"Team ID {t_id}")
            
            pj = t.get("mp", 0)
            g = t.get("w", 0)
            p = t.get("l", 0)
            e = t.get("d", 0)
            pts = t.get("pts", 0)
            
            print(f"  {pos:<4} | {team_name:<25} | {pj:<3} | {g:<3} | {e:<3} | {p:<3} | {pts}")

def mostrar_partidos():
    """Muestra el calendario traduciendo los IDs de equipos y estadios."""
    print(f"\n{'='*115}")
    print(f"{' CALENDARIO DE PARTIDOS (Muestra de los primeros 15) ':^115}")
    print(f"{'='*115}")
    
    res = obtener_json(URLS["games"])
    if not res or "games" not in res:
        return

    print(f"{'ID':<4} | {'Grupo':<6} | {'Partido':<45} | {'Resultado':<10} | {'Fecha Local':<18} | {'Estadio'}")
    print("-" * 115)
    
    for game in res["games"][:15]:
        game_id = game.get("id", "N/A")
        group = game.get("group", "N/A")
        
        home_id = str(game.get("home_team_id"))
        away_id = str(game.get("away_team_id"))
        stadium_id = str(game.get("stadium_id"))
        
        # Traducir IDs a nombres legibles
        home_name = dict_teams.get(home_id, {}).get("name", "TBD")
        away_name = dict_teams.get(away_id, {}).get("name", "TBD")
        stadium_name = dict_stadiums.get(stadium_id, "Unknown Stadium")
        
        match_str = f"{home_name} vs {away_name}"
        
        home_score = game.get("home_score")
        away_score = game.get("away_score")
        finished = str(game.get("finished", "")).upper()
        
        if finished == "TRUE" or (home_score is not None and away_score is not None):
            resultado = f"{home_score} - {away_score}"
        else:
            resultado = "Por jugar"
            
        date = game.get("local_date", "N/A")
        
        print(f"{game_id:<4} | {group:<6} | {match_str:<45} | {resultado:<10} | {date:<18} | {stadium_name}")

if __name__ == "__main__":
    print("Cargando y vinculando datos de la API...")
    cargar_mapeos()
    
    # Lanzar visualizaciones con sentido
    mostrar_equipos()
    mostrar_estadios()
    mostrar_grupos()
    mostrar_partidos()