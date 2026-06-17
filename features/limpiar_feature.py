import asyncio
from features.base_feature import BaseFeature
from telegram import ReplyKeyboardMarkup, KeyboardButton

class LimpiarFeature(BaseFeature):
    def obtener_comando(self): 
        return "limpiar"
        
    def obtener_texto_menu(self): 
        return "🗑️ Limpiar Pantalla"

    async def ejecutar(self, update, context):
        chat_id = update.effective_chat.id
        mensaje_actual_id = update.message.message_id
        
        # 1. Avisar al usuario de la acción en curso
        aviso = await update.message.reply_text("🧹 Despejando el panel de control...")
        aviso_id = aviso.message_id

        # 2. Barrido controlado de los últimos 25 mensajes para limpiar tarjetas viejas
        for i in range(25):
            try:
                target_id = mensaje_actual_id - i
                if target_id == aviso_id:
                    continue
                await context.bot.delete_message(chat_id=chat_id, message_id=target_id)
            except Exception:
                # Salta mensajes viejos de más de 48h o ya borrados sin romper el hilo
                continue

        # Borramos el aviso temporal de limpieza
        try:
            await context.bot.delete_message(chat_id=chat_id, message_id=aviso_id)
        except Exception:
            pass

        # 3. REINYECCIÓN DE INTERFAZ: Reconstruimos la botonera fija para que no se pierda
        teclado = [
            [KeyboardButton("📅 Partidos de Hoy"), KeyboardButton("📊 Seleccionar Grupo")],
            [KeyboardButton("🔔 Configurar Alertas"), KeyboardButton("❓ Ayuda del Bot")],
            [KeyboardButton("🗑️ Limpiar Pantalla")]
        ]
        
        markup_persistente = ReplyKeyboardMarkup(
            teclado, 
            resize_keyboard=True,        
            one_time_keyboard=False,     
            selective=False
        )

        # Enviamos el mensaje de chat limpio recuperando el Front inferior al 100%
        await context.bot.send_message(
            chat_id=chat_id,
            text="✨ **¡Panel de control restablecido!**\n\nSe han limpiado las tarjetas previas del historial para liberar espacio en tu pantalla móvil.",
            reply_markup=markup_persistente,
            parse_mode="Markdown"
        )