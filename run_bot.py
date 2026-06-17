import logging
from bot.telegram_bot import TelegramBotLifecycle

logging.basicConfig(format="%(asctime)s - %(name)s - %(levelname)s - %(message)s", level=logging.INFO)

if __name__ == "__main__":
    print("Iniciando Orquestador Global del Bot...")
    bot_system = TelegramBotLifecycle()
    bot_system.arrancar()