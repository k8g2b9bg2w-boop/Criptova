import requests
import pandas as pd
from ta.momentum import RSIIndicator
from ta.trend import EMAIndicator, MACD
from config import MONEDAS, INTERVALO_ANALISIS, VELAS, RIESGO_BAJO, RIESGO_MEDIO, RIESGO_ALTO


def obtener_datos(simbolo):
    url = f"https://api.binance.com/api/v3/klines?symbol={simbolo}&interval={INTERVALO_ANALISIS}&limit={VELAS}"
    respuesta = requests.get(url, timeout=10)
    datos = respuesta.json()

    cierres = [float(vela[4]) for vela in datos]
    volumenes = [float(vela[5]) for vela in datos]

    return pd.DataFrame({
        "close": cierres,
        "volume": volumenes
    })


def calcular_stake(bankroll, confianza):
    if confianza >= 90:
        return bankroll * RIESGO_ALTO, "Alto"
    elif confianza >= 80:
        return bankroll * RIESGO_MEDIO, "Medio"
    else:
        return bankroll * RIESGO_BAJO, "Bajo"


def analizar_moneda(simbolo, bankroll):
    df = obtener_datos(simbolo)

    cierre = df["close"]
    volumen = df["volume"]
    precio = cierre.iloc[-1]

    rsi = RSIIndicator(close=cierre, window=14).rsi().iloc[-1]
    ema20 = EMAIndicator(close=cierre, window=20).ema_indicator().iloc[-1]
    ema50 = EMAIndicator(close=cierre, window=50).ema_indicator().iloc[-1]

    macd_indicador = MACD(close=cierre)
    macd = macd_indicador.macd().iloc[-1]
    macd_signal = macd_indicador.macd_signal().iloc[-1]

    volumen_actual = volumen.iloc[-1]
    volumen_medio = volumen.rolling(20).mean().iloc[-1]

    puntos_compra = 0
    puntos_venta = 0
    motivos = []

    if rsi < 35:
        puntos_compra += 30
        motivos.append("✅ RSI bajo: posible rebote")
    elif rsi > 65:
        puntos_venta += 30
        motivos.append("✅ RSI alto: posible caída")
    else:
        motivos.append("⚪ RSI neutral")

    if ema20 > ema50:
        puntos_compra += 30
        motivos.append("✅ Tendencia alcista")
    else:
        puntos_venta += 30
        motivos.append("✅ Tendencia bajista")

    if macd > macd_signal:
        puntos_compra += 25
        motivos.append("✅ MACD alcista")
    else:
        puntos_venta += 25
        motivos.append("✅ MACD bajista")

    if volumen_actual > volumen_medio:
        if puntos_compra > puntos_venta:
            puntos_compra += 15
            motivos.append("✅ Volumen fuerte apoyando compra")
        elif puntos_venta > puntos_compra:
            puntos_venta += 15
            motivos.append("✅ Volumen fuerte apoyando venta")
    else:
        motivos.append("⚪ Volumen normal/bajo")

    if puntos_compra >= 75 and puntos_compra > puntos_venta:
        tipo = "🟢 COMPRA"
        confianza = puntos_compra
        stop_loss = precio * 0.97
        take_profit = precio * 1.05
        consejo = "Oportunidad interesante. Respeta el stake recomendado."
    elif puntos_venta >= 75 and puntos_venta > puntos_compra:
        tipo = "🔴 VENTA"
        confianza = puntos_venta
        stop_loss = precio * 1.03
        take_profit = precio * 0.95
        consejo = "Señal bajista. Si estás dentro, vigila salida o protección."
    else:
        tipo = "⚪ ESPERAR"
        confianza = max(puntos_compra, puntos_venta)
        stop_loss = precio
        take_profit = precio
        consejo = "No hay señal clara. Mejor esperar."

    stake, riesgo = calcular_stake(bankroll, confianza)

    return {
        "simbolo": simbolo,
        "tipo": tipo,
        "confianza": confianza,
        "precio": precio,
        "stop_loss": stop_loss,
        "take_profit": take_profit,
        "stake": stake,
        "riesgo": riesgo,
        "motivos": motivos,
        "consejo": consejo
    }


def analizar_mercado(bankroll):
    senales = []

    for moneda in MONEDAS:
        try:
            senal = analizar_moneda(moneda, bankroll)
            if senal["tipo"] != "⚪ ESPERAR":
                senales.append(senal)
        except Exception as e:
            print(f"Error analizando {moneda}: {e}")

    return sorted(senales, key=lambda x: x["confianza"], reverse=True)


def formatear_senal(senal, automatica=False):
    titulo = "🚨 CRIPTOVA ALERTA AUTOMÁTICA" if automatica else "🚀 CRIPTOVA SIGNAL"

    return f"""
━━━━━━━━━━━━━━
{titulo}

{senal["tipo"]}
🪙 Moneda: {senal["simbolo"]}
🔥 Confianza: {senal["confianza"]}/100
⚠️ Stake: {senal["riesgo"]}

💵 Precio actual: {senal["precio"]:.4f} $
🎯 Entrada: {senal["precio"]:.4f} $
🛑 Stop Loss: {senal["stop_loss"]:.4f} $
💰 Take Profit: {senal["take_profit"]:.4f} $

📌 Stake recomendado: {senal["stake"]:.2f} €

🧠 Motivos:
{chr(10).join(senal["motivos"])}

✅ Consejo:
{senal["consejo"]}

⚠️ No garantiza beneficios. Usa siempre gestión de riesgo.
"""