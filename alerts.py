import time
from datetime import datetime

from config import MONEDAS, ANTI_SPAM
from database import cargar_usuarios, guardar_usuarios, guardar_historial
from analysis import analizar_moneda, formatear_senal


async def revisar_alertas_automaticas(context):
    print("Revisando alertas automáticas...")

    usuarios = cargar_usuarios()
    ahora = int(time.time())

    for user_id, user in usuarios.items():
        bankroll = user.get("bankroll")
        alertas_activas = user.get("alertas", [])
        chat_id = user.get("chat_id")
        ultimas_alertas = user.get("ultimas_alertas", {})

        if bankroll is None or not alertas_activas or chat_id is None:
            continue

        for moneda in MONEDAS:
            try:
                senal = analizar_moneda(moneda, bankroll)

                if senal["tipo"] == "⚪ ESPERAR":
                    continue

                if senal["riesgo"] not in alertas_activas:
                    continue

                clave = f"{senal['simbolo']}_{senal['tipo']}_{senal['riesgo']}"
                ultima_vez = ultimas_alertas.get(clave, 0)

                if ahora - ultima_vez < ANTI_SPAM:
                    continue

                fecha_alerta = datetime.now().strftime("%d/%m/%Y %H:%M:%S")

                senal["fecha_alerta"] = fecha_alerta

                texto = formatear_senal(senal, automatica=True)
                texto += f"\n\n🕒 Alerta tomada: {fecha_alerta}"

                await context.bot.send_message(chat_id=chat_id, text=texto)

                guardar_historial(user_id, senal)

                ultimas_alertas[clave] = ahora
                user["ultimas_alertas"] = ultimas_alertas
                usuarios[user_id] = user
                guardar_usuarios(usuarios)

            except Exception as e:
                print(f"Error alerta automática {user_id} {moneda}: {e}")