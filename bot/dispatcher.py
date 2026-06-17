from telegram import Update
from telegram.ext import ContextTypes

class GlobalFeatureDispatcher:
    def __init__(self):
        self.comandos = {}
        self.callbacks = {}
        self.textos_menu = {} # Nueva caché para mapear botones de texto plano

    def registrar_feature(self, feature):
        """Registra automáticamente la funcionalidad según sus propiedades expuestas."""
        cmd = feature.obtener_comando()
        if cmd:
            self.comandos[cmd] = feature
            
        prefix = feature.obtener_callback_prefix()
        if prefix:
            self.callbacks[prefix] = feature
            
        # NUEVO: Registrar textos alternativos de botones del menú inferior
        if hasattr(feature, "obtener_texto_menu") and feature.obtener_texto_menu():
            self.textos_menu[feature.obtener_texto_menu()] = feature

    async def dispatch_comando(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Enrutador automático de comandos tradicionales (/help, /grupo)."""
        cmd = update.message.text.split()[0].replace("/", "").split("@")[0].lower()
        feature = self.comandos.get(cmd)
        if feature:
            await feature.ejecutar(update, context)

    async def dispatch_texto_plano(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Enrutador de clics del menú inferior con Lanzador Automático de seguridad."""
        texto_pulsado = update.message.text
        feature = self.textos_menu.get(texto_pulsado)
        
        if feature:
            # Si el texto coincide con un botón del menú (ej: "📅 Partidos de Hoy"), se ejecuta
            await feature.ejecutar(update, context)
        else:
            # TRUCO: Si escribe cualquier otra cosa (hola, que tal...) y no coincide con el menú,
            # el bot activa de forma automática el StartFeature para pintarle los botones inferiores.
            start_feature = self.comandos.get("start")
            if start_feature:
                await start_feature.ejecutar(update, context)

    async def dispatch_callback(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Enrutador masivo de botones Inline en los mensajes (Callbacks)."""
        query = update.callback_query
        data = query.data
        
        for prefix, feature in self.callbacks.items():
            if data.startswith(prefix):
                await feature.ejecutar(update, context)
                return