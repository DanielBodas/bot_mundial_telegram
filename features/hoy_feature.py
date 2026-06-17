from features.base_feature import BaseFeature
from backend.data_service import WorldCupBackend
from bff.formatters import TelegramResponseFormatter

class HoyFeature(BaseFeature):
    def __init__(self, backend: WorldCupBackend):
        self.backend = backend

    def obtener_comando(self): return "hoy"
    def obtener_texto_menu(self): return "📅 Partidos de Hoy"

    async def ejecutar(self, update, context):
        partidos_hoy = self.backend.fetch_today_matches()
        if not partidos_hoy:
            await update.message.reply_text("📅 No hay partidos programados para la fecha de hoy.")
            return

        # Corregido: Limpiamos el emoji inicial para asegurar la negrita pura en Telegram
        await update.message.reply_text("**PARTIDOS PROGRAMADOS PARA HOY:**", parse_mode="Markdown")
        
        for m in partidos_hoy:
            texto_tarjeta, markup = TelegramResponseFormatter.format_match_card(m)
            await update.message.reply_text(texto_tarjeta, reply_markup=markup, parse_mode="Markdown")