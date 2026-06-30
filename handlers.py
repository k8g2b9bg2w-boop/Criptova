from telegram import Update
from telegram.ext import ContextTypes
from database import (
    asegurar_usuario,
    cargar_usuarios,
    guardar_usuarios,
    guardar_historial,
    guardar_senal_pendiente,
    abrir_operacion,
    agregar_favorito,
)
from analysis import analizar_mercado, formatear_senal
from menus import teclado_inicio, teclado_alertas, teclado_senal, teclado_operaciones


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    asegurar_usuario(update.effective_user.id, update.effective_chat.id)

    texto = """
🚀 Bienvenido a CRIPTOVA

Analizo criptomonedas y te ayudo a gestionar el riesgo según tu bankroll.

Primero configura tu bankroll:

/bank 100

Después puedes analizar el mercado o activar alertas automáticas.

⚠️ Criptova no garantiza ganancias. Solo da señales basadas en indicadores técnicos.
"""
    await update.message.reply_text(texto, reply_markup=teclado_inicio())


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    texto = """
📚 COMANDOS CRIPTOVA

/start - Menú principal
/help - Ayuda
/bank 100 - Guardar bankroll
/estado - Ver bankroll y alertas
/analizar - Buscar oportunidades ahora
/alertas - Configurar alertas
/historial - Ver últimas señales
/operaciones - Ver abiertas, cerradas y estadísticas
"""
    await update.message.reply_text(texto, reply_markup=teclado_inicio())


async def bank(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if len(context.args) == 0:
        await update.message.reply_text("❌ Usa el comando así:\n/bank 100")
        return

    try:
        bankroll = float(context.args[0])
    except ValueError:
        await update.message.reply_text("❌ El bankroll debe ser un número. Ejemplo:\n/bank 100")
        return

    if bankroll <= 0:
        await update.message.reply_text("❌ El bankroll debe ser mayor que 0.")
        return

    usuarios = asegurar_usuario(update.effective_user.id, update.effective_chat.id)
    user_id = str(update.effective_user.id)

    usuarios[user_id]["bankroll"] = bankroll
    guardar_usuarios(usuarios)

    texto = f"""
✅ Bankroll guardado: {bankroll:.2f} €

Criptova calculará el stake así:

🟢 Bajo: {bankroll * 0.01:.2f} €
🟡 Medio: {bankroll * 0.02:.2f} €
🔴 Alto: {bankroll * 0.03:.2f} €
"""
    await update.message.reply_text(texto, reply_markup=teclado_inicio())


async def estado(update: Update, context: ContextTypes.DEFAULT_TYPE):
    usuarios = asegurar_usuario(update.effective_user.id, update.effective_chat.id)
    user_id = str(update.effective_user.id)
    user = usuarios[user_id]

    bankroll = user["bankroll"]
    alertas = user["alertas"]

    if bankroll is None:
        await update.message.reply_text("Todavía no tienes bankroll. Usa:\n/bank 100")
        return

    texto = f"""
📊 Estado actual

💰 Bankroll: {bankroll:.2f} €

Stake bajo: {bankroll * 0.01:.2f} €
Stake medio: {bankroll * 0.02:.2f} €
Stake alto: {bankroll * 0.03:.2f} €

🔔 Alertas automáticas:
{", ".join(alertas) if alertas else "Desactivadas"}
"""
    await update.message.reply_text(texto, reply_markup=teclado_inicio())


async def historial(update: Update, context: ContextTypes.DEFAULT_TYPE):
    usuarios = asegurar_usuario(update.effective_user.id, update.effective_chat.id)
    user_id = str(update.effective_user.id)
    historial_usuario = usuarios[user_id].get("historial", [])

    if not historial_usuario:
        await update.message.reply_text("📂 Todavía no tienes historial de señales.")
        return

    texto = "📂 HISTORIAL DE SEÑALES\n\n"

    for h in historial_usuario[-10:]:
        texto += f"""
━━━━━━━━━━━━━━
🪙 {h["moneda"]}
{h["tipo"]}
🔥 Confianza: {h["confianza"]}/100
⚠️ Riesgo: {h["riesgo"]}
💵 Precio: {h["precio"]:.4f} $
📌 Stake: {h["stake"]:.2f} €
"""

    await update.message.reply_text(texto, reply_markup=teclado_inicio())


async def ejecutar_analisis(update: Update, context: ContextTypes.DEFAULT_TYPE, desde_boton=False):
    usuarios = asegurar_usuario(update.effective_user.id, update.effective_chat.id)
    user_id = str(update.effective_user.id)

    bankroll = usuarios[user_id]["bankroll"]

    if bankroll is None:
        texto = "Primero configura tu bankroll:\n/bank 100"
        if desde_boton:
            await update.callback_query.message.reply_text(texto)
        else:
            await update.message.reply_text(texto)
        return

    if desde_boton:
        await update.callback_query.message.reply_text("🔎 Analizando mercado... espera unos segundos.")
    else:
        await update.message.reply_text("🔎 Analizando mercado... espera unos segundos.")

    senales = analizar_mercado(bankroll)

    if not senales:
        texto = "⚪ Ahora mismo no hay oportunidades claras.\nMejor esperar y no forzar entradas."

        if desde_boton:
            await update.callback_query.message.reply_text(texto, reply_markup=teclado_inicio())
        else:
            await update.message.reply_text(texto, reply_markup=teclado_inicio())

        return

    await update.effective_chat.send_message("📊 CRIPTOVA - OPORTUNIDADES")

    for senal in senales[:3]:
        guardar_historial(user_id, senal)
        guardar_senal_pendiente(user_id, senal)

        await update.effective_chat.send_message(
            formatear_senal(senal),
            reply_markup=teclado_senal(senal)
        )


async def analizar(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await ejecutar_analisis(update, context)


async def menu_alertas(update: Update, context: ContextTypes.DEFAULT_TYPE):
    usuarios = asegurar_usuario(update.effective_user.id, update.effective_chat.id)
    user_id = str(update.effective_user.id)
    alertas = usuarios[user_id]["alertas"]

    texto = """
🔔 Configurar alertas automáticas

Elige qué tipos de señales quieres recibir automáticamente:

🟢 Bajo = señales suaves
🟡 Medio = señales buenas
🔴 Alto = señales fuertes

Puedes combinar varias.
"""
    await update.message.reply_text(texto, reply_markup=teclado_alertas(alertas))


async def botones(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    usuarios = asegurar_usuario(query.from_user.id, query.message.chat_id)
    user_id = str(query.from_user.id)
    data = query.data

    if data == "menu_inicio":
        await query.edit_message_text("🚀 Menú principal de Criptova", reply_markup=teclado_inicio())
        return

    if data == "ver_ayuda":
        texto = """
📚 AYUDA CRIPTOVA

1️⃣ Configura tu bankroll:
/bank 100

2️⃣ Analiza:
Pulsa “📊 Analizar ahora” o escribe /analizar

3️⃣ Configura alertas:
Pulsa “🔔 Configurar alertas”

⚠️ Ninguna señal garantiza beneficios.
"""
        await query.edit_message_text(texto, reply_markup=teclado_inicio())
        return

    if data == "ver_estado":
        user = usuarios[user_id]
        bankroll = user["bankroll"]
        alertas = user["alertas"]

        if bankroll is None:
            texto = "Todavía no tienes bankroll. Usa:\n/bank 100"
        else:
            texto = f"""
📊 Estado actual

💰 Bankroll: {bankroll:.2f} €
🔔 Alertas automáticas: {", ".join(alertas) if alertas else "Desactivadas"}
"""
        await query.edit_message_text(texto, reply_markup=teclado_inicio())
        return

    if data == "ver_historial":
        historial_usuario = usuarios[user_id].get("historial", [])

        if not historial_usuario:
            texto = "📂 Todavía no tienes historial de señales."
        else:
            texto = "📂 HISTORIAL DE SEÑALES\n\n"
            for h in historial_usuario[-10:]:
                texto += f"""
━━━━━━━━━━━━━━
🪙 {h["moneda"]}
{h["tipo"]}
🔥 Confianza: {h["confianza"]}/100
⚠️ Riesgo: {h["riesgo"]}
💵 Precio: {h["precio"]:.4f} $
📌 Stake: {h["stake"]:.2f} €
"""

        await query.edit_message_text(texto, reply_markup=teclado_inicio())
        return

    if data == "analizar_ahora":
        await ejecutar_analisis(update, context, desde_boton=True)
        return

    if data == "menu_alertas":
        alertas = usuarios[user_id]["alertas"]
        await query.edit_message_text(
            "🔔 Configura tus alertas automáticas:",
            reply_markup=teclado_alertas(alertas)
        )
        return

    if data.startswith("toggle_"):
        nivel = data.replace("toggle_", "")
        alertas = usuarios[user_id]["alertas"]

        if nivel in alertas:
            alertas.remove(nivel)
        else:
            alertas.append(nivel)

        usuarios[user_id]["alertas"] = alertas
        guardar_usuarios(usuarios)

        await query.edit_message_text(
            f"🔔 Alertas activas: {', '.join(alertas) if alertas else 'Ninguna'}",
            reply_markup=teclado_alertas(alertas)
        )
        return

    if data == "alertas_off":
        usuarios[user_id]["alertas"] = []
        guardar_usuarios(usuarios)

        await query.edit_message_text(
            "🚫 Todas las alertas automáticas desactivadas.",
            reply_markup=teclado_alertas([])
        )
        return

    if data == "alertas_on":
        usuarios[user_id]["alertas"] = ["Bajo", "Medio", "Alto"]
        guardar_usuarios(usuarios)

        await query.edit_message_text(
            "✅ Todas las alertas automáticas activadas.",
            reply_markup=teclado_alertas(["Bajo", "Medio", "Alto"])
        )
        return
    if data == "menu_operaciones":
        await query.edit_message_text(
            "💼 Panel de operaciones",
            reply_markup=teclado_operaciones()
        )
        return

    if data == "ops_abiertas":
        abiertas = usuarios[user_id].get("operaciones_abiertas", [])

        if not abiertas:
            texto = "🔥 No tienes operaciones abiertas."
        else:
            texto = "🔥 OPERACIONES ABIERTAS\n\n"

            for op in abiertas[-10:]:
                texto += f"""
━━━━━━━━━━━━━━
🪙 {op["moneda"]}
{op["tipo"]}

💵 Entrada: {op["entrada"]:.4f} $
🛑 Stop Loss: {op["stop_loss"]:.4f} $
💰 Take Profit: {op["take_profit"]:.4f} $

📌 Stake: {op["stake"]:.2f} €
🔥 Confianza: {op["confianza"]}/100

"""

        await query.edit_message_text(
            texto,
            reply_markup=teclado_operaciones()
        )
        return

    if data == "ops_cerradas":
        cerradas = usuarios[user_id].get("operaciones_cerradas", [])

        if not cerradas:
            texto = "✅ Todavía no tienes operaciones cerradas."
        else:
            texto = "✅ OPERACIONES CERRADAS\n\n"

            for op in cerradas[-10:]:
                texto += f"""
━━━━━━━━━━━━━━
🪙 {op["moneda"]}

Estado: {op["estado"]}

Entrada: {op["entrada"]:.4f} $
Salida: {op["precio_cierre"]:.4f} $

Resultado: {op["beneficio_pct"]:.2f} %
Beneficio: {op["beneficio_eur"]:.2f} €

"""

        await query.edit_message_text(
            texto,
            reply_markup=teclado_operaciones()
        )
        return

    if data == "ver_estadisticas":
        stats = usuarios[user_id].get("estadisticas", {})

        ganadas = stats.get("ganadas", 0)
        perdidas = stats.get("perdidas", 0)
        beneficio = stats.get("beneficio", 0)

        total = ganadas + perdidas

        if total == 0:
            winrate = 0
        else:
            winrate = ganadas / total * 100

        texto = f"""
📈 ESTADÍSTICAS CRIPTOVA

━━━━━━━━━━━━━━

✅ Ganadas: {ganadas}

❌ Perdidas: {perdidas}

🏆 Winrate: {winrate:.2f} %

💰 Beneficio: {beneficio:.2f} €

━━━━━━━━━━━━━━
"""

        await query.edit_message_text(
            texto,
            reply_markup=teclado_operaciones()
        )
        return
    if data.startswith("abrir_"):
        simbolo = data.replace("abrir_", "")
        operacion = abrir_operacion(user_id, simbolo)

        if operacion is None:
            await query.edit_message_text("❌ No he encontrado esa señal. Vuelve a analizar.")
            return

        texto = f"""
✅ Operación abierta

🪙 Moneda: {operacion["moneda"]}
{operacion["tipo"]}

💵 Entrada: {operacion["entrada"]:.4f} $
🛑 Stop Loss: {operacion["stop_loss"]:.4f} $
💰 Take Profit: {operacion["take_profit"]:.4f} $

📌 Stake: {operacion["stake"]:.2f} €
🔥 Confianza: {operacion["confianza"]}/100

Criptova la guardará como operación abierta.
"""
        await query.edit_message_text(texto, reply_markup=teclado_inicio())
        return

    if data.startswith("fav_"):
        simbolo = data.replace("fav_", "")
        agregar_favorito(user_id, simbolo)

        await query.edit_message_text(
            f"⭐ {simbolo} añadido a favoritos.",
            reply_markup=teclado_inicio()
        )
        return

    if data.startswith("ignorar_"):
        simbolo = data.replace("ignorar_", "")

        await query.edit_message_text(
            f"❌ Señal de {simbolo} ignorada.",
            reply_markup=teclado_inicio()
        )
        return