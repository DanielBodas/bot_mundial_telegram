from features.base_feature import BaseFeature
from backend.data_service import WorldCupBackend
from bff.formatters import TelegramResponseFormatter

class EquipoFeature(BaseFeature):
    def __init__(self, backend: WorldCupBackend):
        self.backend = backend

    def obtener_comando(self): return "equipo"

    async def ejecutar(self, update, context):
        if not context.args:
            await update.message.reply_text("❌ Indica el equipo (en inglés). Ejemplo: `/equipo Spain`")
            return
        pais = " ".join(context.args)
        await self.enviar_partidos_pais(update, pais)

    async def enviar_partidos_pais(self, update, pais: str):
        datos_puros = self.backend.fetch_team_matches(pais)
        if not datos_puros:
            # Detectar si viene de un mensaje de texto o de un click de botón callback
            msg = update.message if update.message else update.callback_query.message
            await msg.reply_text(f"❌ No encontré partidos para '{pais}'.")
            return
        
        msg = update.message if update.message else update.callback_query.message
        for m in datos_puros:
            texto_tarjeta, markup = TelegramResponseFormatter.format_match_card(m)
            await msg.reply_text(texto_tarjeta, reply_markup=markup, parse_mode="Markdown")