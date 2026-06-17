from features.base_feature import BaseFeature

class HelpFeature(BaseFeature):
    def obtener_comando(self): return "help"
    def obtener_texto_menu(self): return "❓ Ayuda del Bot"  # NUEVO ASOCIADOR

    async def ejecutar(self, update, context):
        mensaje_ayuda = (
            "❓ **GUÍA DE USO INTERACTIVO DE NUESTRO PANEL** ❓\n\n"
            "• Pulse **📅 Partidos de Hoy** para saber qué encuentros se juegan en la fecha actual.\n\n"
            "• Pulse **📊 Seleccionar Grupo** para desplegar una botonera de la A a la L. "
            "Al elegir un grupo, aparecerá la clasificación junto con botones táctiles para navegar "
            "hacia los partidos particulares de cada selección nacional."
        )
        await update.message.reply_text(mensaje_ayuda, parse_mode="Markdown")