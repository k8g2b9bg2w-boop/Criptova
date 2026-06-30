from telegram.ext import ApplicationBuilder, CommandHandler, CallbackQueryHandler
from config import TOKEN, INTERVALO_ALERTAS
from handlers import start, help_command, bank, estado, analizar, menu_alertas, botones, historial
from alerts import revisar_alertas_automaticas
from operations import revisar_operaciones_abiertas

def main():
    app = ApplicationBuilder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("bank", bank))
    app.add_handler(CommandHandler("estado", estado))
    app.add_handler(CommandHandler("analizar", analizar))
    app.add_handler(CommandHandler("alertas", menu_alertas))
    app.add_handler(CommandHandler("historial", historial))

    app.add_handler(CallbackQueryHandler(botones))

    app.job_queue.run_repeating(
        revisar_alertas_automaticas,
        interval=INTERVALO_ALERTAS,
        first=20
    )
    app.job_queue.run_repeating(
        revisar_operaciones_abiertas,
        interval=60,
        first=30
    )
    print("Criptova funcionando profesionalmente...")
    app.run_polling()


if __name__ == "__main__":
    main()