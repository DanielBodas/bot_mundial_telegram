from telegram import Update
from telegram.ext import ContextTypes

class BaseFeature:
    """Contrato que toda funcionalidad del bot debe cumplir."""
    def obtener_comando(self) -> str:
        """Devuelve el nombre del comando (ej: 'grupo') o None si es un callback."""
        return None

    def obtener_callback_prefix(self) -> str:
        """Devuelve el prefijo de botón que maneja (ej: 'stats_') o None."""
        return None

    async def ejecutar(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        raise NotImplementedError