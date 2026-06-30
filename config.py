import os
from dotenv import load_dotenv

load_dotenv()

TOKEN = os.getenv("TELEGRAM_TOKEN")

USUARIOS_FILE = "usuarios.json"

MONEDAS = [
    "BTCUSDT", "ETHUSDT", "SOLUSDT", "BNBUSDT", "XRPUSDT",
    "ADAUSDT", "DOGEUSDT", "AVAXUSDT", "LINKUSDT", "SUIUSDT"
]

INTERVALO_ANALISIS = "1h"
VELAS = 150

INTERVALO_ALERTAS = 300
ANTI_SPAM = 3600

RIESGO_BAJO = 0.01
RIESGO_MEDIO = 0.02
RIESGO_ALTO = 0.03