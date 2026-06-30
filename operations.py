import requests
from database import cargar_usuarios, guardar_usuarios


def obtener_precio_actual(simbolo):
    url = f"https://api.binance.com/api/v3/ticker/price?symbol={simbolo}"
    respuesta = requests.get(url, timeout=10)
    datos = respuesta.json()
    return float(datos["price"])


def revisar_operaciones_usuario(user_id, user):
    operaciones = user.get("operaciones_abiertas", [])
    cerradas = []
    mensajes = []

    for op in operaciones:
        simbolo = op["moneda"]
        precio = obtener_precio_actual(simbolo)

        entrada = op["entrada"]
        stop_loss = op["stop_loss"]
        take_profit = op["take_profit"]
        stake = op["stake"]
        tipo = op["tipo"]

        if "COMPRA" in tipo:
            if precio >= take_profit:
                beneficio_pct = ((take_profit - entrada) / entrada) * 100
                beneficio_eur = stake * (beneficio_pct / 100)

                op["estado"] = "ganada"
                op["precio_cierre"] = take_profit
                op["beneficio_pct"] = beneficio_pct
                op["beneficio_eur"] = beneficio_eur

                cerradas.append(op)

                mensajes.append(f"""
🎯 TAKE PROFIT ALCANZADO

🪙 {simbolo}
✅ Operación ganada

Entrada: {entrada:.4f} $
Salida: {take_profit:.4f} $

📈 Resultado: +{beneficio_pct:.2f} %
💰 Beneficio estimado: +{beneficio_eur:.2f} €
""")

            elif precio <= stop_loss:
                perdida_pct = ((entrada - stop_loss) / entrada) * 100
                perdida_eur = stake * (perdida_pct / 100)

                op["estado"] = "perdida"
                op["precio_cierre"] = stop_loss
                op["beneficio_pct"] = -perdida_pct
                op["beneficio_eur"] = -perdida_eur

                cerradas.append(op)

                mensajes.append(f"""
🛑 STOP LOSS TOCADO

🪙 {simbolo}
❌ Operación perdida

Entrada: {entrada:.4f} $
Salida: {stop_loss:.4f} $

📉 Resultado: -{perdida_pct:.2f} %
💸 Pérdida estimada: -{perdida_eur:.2f} €
""")

    operaciones_restantes = [op for op in operaciones if op not in cerradas]

    user["operaciones_abiertas"] = operaciones_restantes
    user.setdefault("operaciones_cerradas", [])
    user["operaciones_cerradas"].extend(cerradas)

    estadisticas = user.get("estadisticas", {
        "ganadas": 0,
        "perdidas": 0,
        "beneficio": 0
    })

    for op in cerradas:
        if op["estado"] == "ganada":
            estadisticas["ganadas"] += 1
        elif op["estado"] == "perdida":
            estadisticas["perdidas"] += 1

        estadisticas["beneficio"] += op["beneficio_eur"]

    user["estadisticas"] = estadisticas

    return user, mensajes


async def revisar_operaciones_abiertas(context):
    print("Revisando operaciones abiertas...")

    usuarios = cargar_usuarios()

    for user_id, user in usuarios.items():
        chat_id = user.get("chat_id")

        if not chat_id:
            continue

        user_actualizado, mensajes = revisar_operaciones_usuario(user_id, user)

        usuarios[user_id] = user_actualizado
        guardar_usuarios(usuarios)

        for mensaje in mensajes:
            await context.bot.send_message(chat_id=chat_id, text=mensaje)