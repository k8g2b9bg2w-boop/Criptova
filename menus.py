from telegram import InlineKeyboardButton, InlineKeyboardMarkup


def teclado_inicio():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("📊 Analizar ahora", callback_data="analizar_ahora")],
        [InlineKeyboardButton("🔔 Configurar alertas", callback_data="menu_alertas")],
        [InlineKeyboardButton("📈 Ver estado", callback_data="ver_estado")],
        [InlineKeyboardButton("📂 Historial", callback_data="ver_historial")],
        [InlineKeyboardButton("💼 Operaciones", callback_data="menu_operaciones")],
        [InlineKeyboardButton("📚 Ayuda", callback_data="ver_ayuda")]
    ])


def teclado_alertas(alertas):

    def check(nombre):
        return "✅" if nombre in alertas else "⬜"

    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton(f"{check('Bajo')} Bajo", callback_data="toggle_Bajo"),
            InlineKeyboardButton(f"{check('Medio')} Medio", callback_data="toggle_Medio"),
            InlineKeyboardButton(f"{check('Alto')} Alto", callback_data="toggle_Alto")
        ],
        [InlineKeyboardButton("🚫 Desactivar todas", callback_data="alertas_off")],
        [InlineKeyboardButton("✅ Activar todas", callback_data="alertas_on")],
        [InlineKeyboardButton("⬅️ Volver al menú", callback_data="menu_inicio")]
    ])


def teclado_senal(senal):

    simbolo = senal["simbolo"]

    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton(
                "✅ Abrir operación",
                callback_data=f"abrir_{simbolo}"
            )
        ],
        [
            InlineKeyboardButton(
                "⭐ Favorito",
                callback_data=f"fav_{simbolo}"
            ),
            InlineKeyboardButton(
                "❌ Ignorar",
                callback_data=f"ignorar_{simbolo}"
            )
        ],
        [
            InlineKeyboardButton(
                "⬅️ Menú",
                callback_data="menu_inicio"
            )
        ]
    ])


def teclado_operaciones():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("🔥 Operaciones abiertas", callback_data="ops_abiertas")],
        [InlineKeyboardButton("✅ Operaciones cerradas", callback_data="ops_cerradas")],
        [InlineKeyboardButton("📈 Estadísticas", callback_data="ver_estadisticas")],
        [InlineKeyboardButton("⬅️ Menú", callback_data="menu_inicio")]
    ])