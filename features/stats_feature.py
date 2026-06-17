# features/start_feature.py
from features.base_feature import BaseFeature
from telegram import ReplyKeyboardMarkup, KeyboardButton

class StartFeature(BaseFeature):
    def obtener_comando(self): 
        return "start"

    async def ejecutar(self, update, context):
        # Diseñamos los botones permanentes optimizados para móviles
        teclado = [
            [KeyboardButton("📅 Partidos de Hoy"), KeyboardButton("📊 Seleccionar Grupo")],
            [KeyboardButton("🔔 Configurar Alertas"), KeyboardButton("❓ Ayuda del Bot")],
            [KeyboardButton("🗑️ Limpiar Pantalla")] # <- NUEVO BOTÓN EXCLUSIVO
        ]
        
        markup_persistente = ReplyKeyboardMarkup(
            teclado, 
            resize_keyboard=True,        
            one_time_keyboard=False,     
            selective=False
        )
        
        mensaje = (
            "⚽ **¡SISTEMA INTERACTIVO DEL MUNDIAL 2026 ACTIVADO!** ⚽\n\n"
            "Utiliza los **botones táctiles permanentes** de la parte inferior para gestionar y consultar toda la información del torneo sin teclear nada 👇"
        )
        
        await update.message.reply_text(mensaje, reply_markup=markup_persistente, parse_mode="Markdown")