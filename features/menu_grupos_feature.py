from features.base_feature import BaseFeature
from telegram import InlineKeyboardButton, InlineKeyboardMarkup

class MenuGruposFeature(BaseFeature):
    def obtener_comando(self): return "listagrupos"
    def obtener_texto_menu(self): return "📊 Seleccionar Grupo"

    async def ejecutar(self, update, context):
        letras_grupos = ["A", "B", "C", "D", "E", "F", "G", "H", "I", "J", "K", "L"]
        
        grid_botones = []
        fila = []
        
        for letra in letras_grupos:
            # Asociamos cada botón a un callback interno del sistema
            botón = InlineKeyboardButton(text=f"Grupo {letra}", callback_data=f"gmenu_{letra}")
            fila.append(botón)
            if len(fila) == 3: # Grid estético de 3 columnas de botones
                grid_botones.append(fila)
                fila = []
                
        if fila:
            grid_botones.append(fila)

        reply_markup = InlineKeyboardMarkup(grid_botones)
        await update.message.reply_text("🗂️ **Selecciona el grupo que deseas consultar:**", reply_markup=reply_markup, parse_mode="Markdown")