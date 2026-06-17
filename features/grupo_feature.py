from features.base_feature import BaseFeature
from backend.data_service import WorldCupBackend
from bff.formatters import TelegramResponseFormatter

class GrupoFeature(BaseFeature):
    def __init__(self, backend: WorldCupBackend):
        self.backend = backend

    def obtener_comando(self): return "grupo"

    async def ejecutar(self, update, context):
        if not context.args:
            await update.message.reply_text("❌ Indica el grupo. Ejemplo: `/grupo A`")
            return
        letra = context.args[0].upper()
        datos_puros = self.backend.fetch_group_standings(letra)
        if not datos_puros:
            await update.message.reply_text(f"❌ El Grupo {letra} no existe.")
            return
            
        texto_front, markup_botones = TelegramResponseFormatter.format_group(letra, datos_puros)
        await update.message.reply_text(texto_front, reply_markup=markup_botones, parse_mode="Markdown")