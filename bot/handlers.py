from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes
from core.data_models import WorldCupDataService

class BotCommandHandler:
    def __init__(self, data_service: WorldCupDataService, usuarios_alertas_set: set):
        self.data_service = data_service
        self.usuarios_alertas = usuarios_alertas_set

    async def start(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        chat_id = update.effective_chat.id
        self.usuarios_alertas.add(chat_id)
        mensaje = (
            "⚽ **¡Bienvenido al Bot Dinámico del Mundial 2026!** ⚽\n\n"
            "**Comandos:**\n"
            "🔹 `/grupo <Letra>` - Clasificación actual.\n"
            "🔹 `/equipo <Nombre>` - Ver calendario con botones interactivos.\n"
            "🔹 `/alertas` - Activar/desactivar alertas en vivo."
        )
        await update.message.reply_text(mensaje, parse_mode="Markdown")

    async def grupo(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        if not context.args:
            await update.message.reply_text("❌ Indica el grupo. Ejemplo: `/grupo A`")
            return

        grupo_letra = context.args[0].upper()
        todos_los_grupos = self.data_service.get_all_groups_standings()
        standings = todos_los_grupos.get(grupo_letra)

        if not standings:
            await update.message.reply_text(f"❌ El Grupo {grupo_letra} no existe.")
            return

        texto = f"📊 **CLASIFICACIÓN - GRUPO {grupo_letra}**\n"
        texto += "`Pos | Equipo                   | PTS | PJ`\n"
        texto += "---------------------------------------\n"
        for t in standings:
            texto += f"`{t['pos']:<3} | {t['name']:<24} | {t['pts']:<3} | {t['mp']:<2}`\n"

        await update.message.reply_text(texto, parse_mode="Markdown")

    async def equipo(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        if not context.args:
            await update.message.reply_text("❌ Indica el equipo en inglés. Ejemplo: `/equipo Mexico`")
            return

        busqueda = " ".join(context.args)
        matches = self.data_service.get_matches_by_team(busqueda)

        if not matches:
            await update.message.reply_text(f"❌ No encontré partidos para '{busqueda}'.")
            return

        await update.message.reply_text(f"📅 **Partidos programados para {busqueda}:**")

        # Enviamos cada partido con un botón dinámico propio acoplado a su ID
        for m in matches:
            texto_partido = f"▪️ [{m['fase']}] *{m['home_name']} {m['score']} {m['away_name']}*\n🗓️ _Fecha:_ {m['date']}"
            
            # El truco dinámico está aquí: guardamos "stats_<ID>" en el botón
            botones = [
                [InlineKeyboardButton(text="📊 Ver Estadísticas y Goleadores", callback_data=f"stats_{m['id']}")]
            ]
            reply_markup = InlineKeyboardMarkup(botones)
            
            await update.message.reply_text(texto_partido, reply_markup=reply_markup, parse_mode="Markdown")

    async def alertas(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        chat_id = update.effective_chat.id
        if chat_id in self.usuarios_alertas:
            self.usuarios_alertas.remove(chat_id)
            await update.message.reply_text("🔕 Notificaciones desactivadas.")
        else:
            self.usuarios_alertas.add(chat_id)
            await update.message.reply_text("🔔 Notificaciones activadas.")

    async def manejar_callback_botones(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """MANEJADOR DINÁMICO: Se ejecuta al pulsar cualquier botón en Telegram."""
        query = update.callback_query
        await query.answer() # Notifica a Telegram que recibimos el click

        data = query.data
        if data.startswith("stats_"):
            match_id = data.split("_")[1]
            stats = self.data_service.get_match_statistics(match_id)

            if not stats:
                await query.message.reply_text("⚠️ No se pudieron obtener las estadísticas de este partido.")
                return

            texto_stats = (
                f"⚽ **ESTADÍSTICAS DEL PARTIDO** ⚽\n"
                f"🏆 *Fase:* Grupo {stats['group']} (Jornada {stats['matchday']})\n"
                f"⏱️ *Estado:* `{stats['elapsed']}`\n"
                f"-----------------------------------------\n"
                f"🔥 **{stats['home_name']} {stats['score']} {stats['away_name']}**\n"
                f"-----------------------------------------\n"
                f"🏟️ *Estadio:* {stats['stadium']}\n"
                f"📅 *Fecha Local:* {stats['date']}\n\n"
                f"🎯 **Goleadores:**\n"
                f"👕 *{stats['home_name']}:* {stats['scorers_home']}\n"
                f"👕 *{stats['away_name']}:* {stats['scorers_away']}"
            )
            
            # Enviar el reporte detallado al usuario como un mensaje nuevo
            await query.message.reply_text(texto_stats, parse_mode="Markdown")