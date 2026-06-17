import os
import logging
import pkgutil
import importlib
import inspect
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, MessageHandler, filters

from config.settings import TELEGRAM_TOKEN, MONITOR_INTERVAL_SECONDS
from bot.dispatcher import GlobalFeatureDispatcher
from infrastructure.api_client import WorldCupAPIClient
from backend.data_service import WorldCupBackend
from features.base_feature import BaseFeature

class TelegramBotLifecycle:
    def __init__(self):
        self.api_client = WorldCupAPIClient()
        self.backend = WorldCupBackend(self.api_client)
        self.dispatcher = GlobalFeatureDispatcher()
        self.usuarios_alertas = set()

    def compilar_funcionalidades(self):
        """AUTODISCOVERY DINÁMICO: Escanea e inyecta dependencias automáticamente."""
        self.backend.init_cache()
        
        bot_dir = os.path.dirname(os.path.abspath(__file__))
        proyecto_raiz = os.path.dirname(bot_dir)
        path_features = os.path.join(proyecto_raiz, "features")
        
        print("-> Iniciando escaneo dinámico automático de componentes...")

        for _, module_name, _ in pkgutil.iter_modules([path_features]):
            if module_name == "base_feature":
                continue
                
            try:
                modulo_objeto = importlib.import_module(f"features.{module_name}")
                for atributo_nombre in dir(modulo_objeto):
                    atributo = getattr(modulo_objeto, atributo_nombre)
                    
                    if isinstance(atributo, type) and issubclass(atributo, BaseFeature) and atributo is not BaseFeature:
                        constructor_params = inspect.signature(atributo.__init__).parameters
                        
                        kwargs = {}
                        if "backend" in constructor_params:
                            kwargs["backend"] = self.backend
                        if "usuarios_alertas_set" in constructor_params:
                            kwargs["usuarios_alertas_set"] = self.usuarios_alertas
                            
                        instancia_feature = atributo(**kwargs)
                        self.dispatcher.registrar_feature(instancia_feature)
                        print(f"   [Cargado] Módulo '{module_name}' -> Clase '{atributo_nombre}'")
                        
            except Exception as e:
                logging.error(f"Error al cargar módulo '{module_name}': {e}")

    def arrancar(self):
        self.compilar_funcionalidades()
        app = Application.builder().token(TELEGRAM_TOKEN).build()

        # 1. Enrutar comandos con barra (/)
        if self.dispatcher.comandos:
            app.add_handler(CommandHandler(list(self.dispatcher.comandos.keys()), self.dispatcher.dispatch_comando))
        
        # 2. NUEVO: Enrutar clics del teclado inferior persistente (Texto Plano)
        app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, self.dispatcher.dispatch_texto_plano))
        
        # 3. Enrutar clics de botones integrados en mensajes (Inline)
        app.add_handler(CallbackQueryHandler(self.dispatcher.dispatch_callback))

        print("[OK] Servidor Dispatcher escuchando de forma 100% dinámica y táctil.")
        print("=========================================")
        app.run_polling()