from features.base_feature import BaseFeature

class AlertasFeature(BaseFeature):
    def __init__(self, usuarios_alertas_set: set):
        self.usuarios_alertas = usuarios_alertas_set

    def obtener_comando(self): return "alertas"
    def obtener_texto_menu(self): return "🔔 Configurar Alertas"

    async def ejecutar(self, update, context):
        chat_id = update.effective_chat.id
        if chat_id in self.usuarios_alertas:
            self.usuarios_alertas.remove(chat_id)
            await update.message.reply_text("🔕 Notificaciones automáticas de goles **desactivadas**.")
        else:
            self.usuarios_alertas.add(chat_id)
            await update.message.reply_text("🔔 Notificaciones automáticas de goles **activadas**.")