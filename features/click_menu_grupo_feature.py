from features.base_feature import BaseFeature
from backend.data_service import WorldCupBackend
from bff.formatters import TelegramResponseFormatter

class ClickMenuGrupoFeature(BaseFeature):
    def __init__(self, backend: WorldCupBackend):
        self.backend = backend

    def obtener_callback_prefix(self): return "gmenu_"

    async def ejecutar(self, update, context):
        query = update.callback_query
        await query.answer()
        
        grupo_letra = query.data.split("_")[1]
        datos_puros = self.backend.fetch_group_standings(grupo_letra)
        
        if not datos_puros:
            await query.message.reply_text(f"❌ Error al recuperar los datos del Grupo {grupo_letra}")
            return
            
        texto_front, markup_botones = TelegramResponseFormatter.format_group(grupo_letra, datos_puros)
        await query.message.reply_text(texto_front, reply_markup=markup_botones, parse_mode="Markdown")