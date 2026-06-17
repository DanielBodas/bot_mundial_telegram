from features.base_feature import BaseFeature
from telegram import ReplyKeyboardMarkup, KeyboardButton

class StartFeature(BaseFeature):
    def obtener_comando(self): return "start"

    async def ejecutar(self, update, context):
        # Creamos la botonera persistente de la parte inferior
        teclado = [
            [KeyboardButton("📅 Partidos de Hoy"), KeyboardButton("📊 Seleccionar Grupo")],
            [KeyboardButton("🔔 Configurar Alertas"), KeyboardButton("❓ Ayuda del Bot")]
        ]
        # resize_keyboard=True hace que los botones se adapten al tamaño de la pantalla móvil de forma estética
        markup_persistente = ReplyKeyboardMarkup(teclado, resize_keyboard=True)
        
        mensaje = (
            "⚽ **¡BIENVENIDO AL SISTEMA INTERACTIVO DEL MUNDIAL 2026!** ⚽\n\n"
            "Ya no necesitas teclear comandos. A partir de ahora puedes navegar por "
            "toda la información del torneo utilizando los **botones táctiles permanentes** de la parte inferior 👇"
        )
        await update.message.reply_text(mensaje, reply_markup=markup_persistente, parse_mode="Markdown")