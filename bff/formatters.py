from telegram import InlineKeyboardButton, InlineKeyboardMarkup

BANDERAS = {
    "Argentina": "🇦🇷", "Australia": "🇦🇺", "Austria": "🇦🇹", "Algeria": "🇩🇿",
    "Belgium": "🇧🇪", "Brazil": "🇧🇷", "Bosnia and Herzegovina": "🇧🇦",
    "Canada": "🇨🇦", "Cape Verde": "🇨🇻", "Colombia": "🇨🇴", "Croatia": "🇭🇷", 
    "Curaçao": "🇨🇼", "Czech Republic": "🇨🇿", "Democratic Republic of the Congo": "🇨🇩", 
    "Ecuador": "🇪🇨", "Egypt": "🇪🇬", "England": "🏴󠁧󠁢󠁥󠁮󠁧󠁿", "France": "🇫🇷", 
    "Germany": "🇩🇪", "Ghana": "🇬🇭", "Haiti": "🇭🇹", "Iran": "🇮🇷", "Iraq": "🇮🇶", 
    "Ivory Coast": "🇨🇮", "Japan": "🇯🇵", "Jordan": "🇯🇴", "Morocco": "🇲🇦", 
    "Mexico": "🇲🇽", "Netherlands": "🇳🇱", "New Zealand": "🇳🇿", "Norway": "🇳🇴",
    "Panama": "🇵🇦", "Paraguay": "🇵🇾", "Portugal": "🇵🇹", "Qatar": "🇶🇦", 
    "Saudi Arabia": "🇸🇦", "Scotland": "🏴󠁧󠁢󠁳󠁣󠁴󠁿", "Senegal": "🇸🇳", "Spain": "🇪🇸", 
    "Sweden": "🇸🇪", "Switzerland": "🇨🇭", "Tunisia": "🇹🇳", "Turkey": "🇹🇷",
    "United States": "🇺🇸", "Uruguay": "🇺🇾", "Uzbekistan": "🇺🇿"
}

ESTADOS = {
    "finalizado": "🏁 Finalizado",
    "en_juego": "🟢 EN VIVO",
    "programado": "⏳ Próximamente"
}

class TelegramResponseFormatter:
    
    @staticmethod
    def get_flag(country_name: str) -> str:
        return BANDERAS.get(country_name, "🏳️")

    @staticmethod
    def format_group(grupo_letra: str, standings: list) -> tuple:
        texto = f"🏆 *MUNDIAL 2026 | GRUPO {grupo_letra}*\n"
        texto += "▬▬▬▬▬▬▬▬▬▬▬▬▬▬▬▬▬\n"
        
        botones_equipos = []
        fila_actual = []
        
        for t in standings:
            flag = TelegramResponseFormatter.get_flag(t['name'])
            texto += f" {t['pos']}. {flag} *{t['name']}* ➔ {t['pts']} PTS ({t['mp']} PJ)\n"
            
            botón = InlineKeyboardButton(text=f"{flag} {t['name']}", callback_data=f"team_{t['name']}")
            fila_actual.append(botón)
            if len(fila_actual) == 2:
                botones_equipos.append(fila_actual)
                fila_actual = []
                
        if fila_actual:
            botones_equipos.append(fila_actual)
            
        texto += "▬▬▬▬▬▬▬▬▬▬▬▬▬▬▬▬▬\n"
        texto += "💡 _Pulsa en un equipo para desplegar sus partidos._"
        
        return texto, InlineKeyboardMarkup(botones_equipos)

    @staticmethod
    def format_match_card(m: dict) -> tuple:
        f_home = TelegramResponseFormatter.get_flag(m['home'])
        f_away = TelegramResponseFormatter.get_flag(m['away'])
        
        if m['estado'] == "programado":
            status_text = ESTADOS["programado"]
            info_partido = f"{f_home} {m['home']}  *vs*  {f_away} {m['away']}"
            
            # Formateamos el indicador de jornada basado en tu parrilla oficial
            indicador_dia = "🌙 (Mañana en la madrugada)" if m['dia_espana'] == "manana" else "🌆 (Esta noche)"
            linea_tiempo = f"⏰ *Hora España:* {m['hora_espana']} {indicador_dia}"
        
        elif m['estado'] == "en_juego":
            status_text = ESTADOS["en_juego"]
            info_partido = f"{f_home} {m['home']}  *{m['score']}*  {f_away} {m['away']}"
            linea_tiempo = f"⏱ *Minuto:* {m['elapsed']}"
            
        else: # Finalizado
            status_text = ESTADOS["finalizado"]
            info_partido = f"{f_home} {m['home']}  *{m['score']}*  {f_away} {m['away']}"
            linea_tiempo = f"🏁 *Partido Concluido*"

        texto = (
            f"📌 *{m['fase']}* ┃ {status_text}\n"
            f"⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯\n"
            f"{info_partido}\n"
            f"⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯\n"
            f"{linea_tiempo}\n"
        )
        
        botones = [[InlineKeyboardButton(text="📊 Ver Detalles", callback_data=f"stats_{m['id']}")]]
        return texto, InlineKeyboardMarkup(botones)

    @staticmethod
    def format_match_details(s: dict) -> str:
        f_home = TelegramResponseFormatter.get_flag(s['home'])
        f_away = TelegramResponseFormatter.get_flag(s['away'])
        
        if s['estado'] == 'programado':
            marcador = "vs"
            estado_detalle = "Por jugar"
            indicador_dia = "🌙 (Mañana en la madrugada)" if s['dia_espana'] == "manana" else "🌆 (Esta noche)"
            linea_hora = f"⏰ *Hora España:* {s['hora_espana']} {indicador_dia}"
        else:
            marcador = s['score']
            estado_detalle = f"En juego ({s['elapsed']})" if s['estado'] == 'en_juego' else "Finalizado"
            linea_hora = f"⏰ *Hora España:* {s['hora_espana']}"

        return (
            f"📋 **DETALLES DEL ENCUENTRO**\n"
            f"⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯\n"
            f"🏆 *Fase:* {s['fase']}\n"
            f"⏱ *Estado:* `{estado_detalle}`\n"
            f"{linea_hora}\n"
            f"🏟 *Estadio:* {s['stadium_name']}\n"
            f"⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯\n"
            f"{f_home} *{s['home']}* `{marcador}`  {f_away} *{s['away']}*\n"
            f"⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯\n\n"
            f"🎯 **Goleadores:**\n"
            f"🔹 {f_home} {s['home']}: {s['scorers_home']}\n"
            f"🔹 {f_away} {s['away']}: {s['scorers_away']}\n"
        )