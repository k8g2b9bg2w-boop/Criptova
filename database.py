import json
from config import USUARIOS_FILE


def cargar_usuarios():
    try:
        with open(USUARIOS_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return {}


def guardar_usuarios(usuarios):
    with open(USUARIOS_FILE, "w", encoding="utf-8") as f:
        json.dump(usuarios, f, indent=4, ensure_ascii=False)


def asegurar_usuario(user_id, chat_id=None):
    usuarios = cargar_usuarios()
    user_id = str(user_id)

    if user_id not in usuarios:
        usuarios[user_id] = {
            "bankroll": None,
            "chat_id": chat_id,
            "alertas": [],
            "ultimas_alertas": {},
            "historial": [],
            "favoritos": [],
            "operaciones_abiertas": [],
            "estadisticas": {
                "ganadas": 0,
                "perdidas": 0,
                "beneficio": 0
            }
        }

    usuario = usuarios[user_id]

    usuario.setdefault("bankroll", None)
    usuario.setdefault("chat_id", chat_id)
    usuario.setdefault("alertas", [])
    usuario.setdefault("ultimas_alertas", {})
    usuario.setdefault("historial", [])
    usuario.setdefault("favoritos", [])
    usuario.setdefault("operaciones_abiertas", [])
    usuario.setdefault("estadisticas", {
        "ganadas": 0,
        "perdidas": 0,
        "beneficio": 0
    })

    if chat_id is not None:
        usuario["chat_id"] = chat_id

    guardar_usuarios(usuarios)
    return usuarios


def guardar_historial(user_id, senal):
    usuarios = cargar_usuarios()
    user_id = str(user_id)

    if user_id not in usuarios:
        return

    historial = usuarios[user_id].get("historial", [])

    historial.append({
        "moneda": senal["simbolo"],
        "tipo": senal["tipo"],
        "precio": senal["precio"],
        "stake": senal["stake"],
        "confianza": senal["confianza"],
        "riesgo": senal["riesgo"]
    })

    usuarios[user_id]["historial"] = historial[-20:]
    guardar_usuarios(usuarios)
from datetime import datetime


def guardar_senal_pendiente(user_id, senal):
    usuarios = cargar_usuarios()
    user_id = str(user_id)

    if user_id not in usuarios:
        return

    usuarios[user_id].setdefault("senales_pendientes", {})
    usuarios[user_id]["senales_pendientes"][senal["simbolo"]] = senal

    guardar_usuarios(usuarios)


def abrir_operacion(user_id, simbolo):
    usuarios = cargar_usuarios()
    user_id = str(user_id)

    user = usuarios[user_id]
    senal = user.get("senales_pendientes", {}).get(simbolo)

    if not senal:
        return None

    operacion = {
        "moneda": senal["simbolo"],
        "tipo": senal["tipo"],
        "entrada": senal["precio"],
        "stop_loss": senal["stop_loss"],
        "take_profit": senal["take_profit"],
        "stake": senal["stake"],
        "confianza": senal["confianza"],
        "riesgo": senal["riesgo"],
        "fecha": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "estado": "abierta"
    }

    user.setdefault("operaciones_abiertas", [])
    user["operaciones_abiertas"].append(operacion)

    guardar_usuarios(usuarios)
    return operacion


def agregar_favorito(user_id, simbolo):
    usuarios = cargar_usuarios()
    user_id = str(user_id)

    user = usuarios[user_id]
    user.setdefault("favoritos", [])

    if simbolo not in user["favoritos"]:
        user["favoritos"].append(simbolo)

    guardar_usuarios(usuarios)