import os
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
import speech_recognition as sr
from pydub import AudioSegment


TOKEN = '8657944416:AAE86Cvf82B1SY4UEmzywVXCit0YQkoppqg'


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.message.from_user
    await update.message.reply_text(f'Привет, {user.first_name}!')

async def handle_voice(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # Скачиваем голосовое сообщение
    voice_file = await update.message.voice.get_file()
    await voice_file.download_to_drive('voice.ogg')

    # Конвертируем OGG → WAV
    audio = AudioSegment.from_ogg('voice.ogg')
    audio.export('voice.wav', format='wav')

    # Распознаём речь
    recognizer = sr.Recognizer()
    with sr.AudioFile('voice.wav') as source:
        audio_data = recognizer.record(source)
        try:
            text = recognizer.recognize_google(audio_data, language='ru-RU')
            await update.message.reply_text(f'Вы сказали: {text}')
        except sr.UnknownValueError:
            await update.message.reply_text('Не понял, что вы сказали.')
        except sr.RequestError:
            await update.message.reply_text('Ошибка сервиса распознавания.')

    # Удаляем временные файлы
    os.remove('voice.ogg')
    os.remove('voice.wav')

def main():
    application = Application.builder().token(TOKEN).build()
    application.add_handler(CommandHandler("start", start))
    application.add_handler(MessageHandler(filters.VOICE, handle_voice))
    application.run_polling()

if __name__ == '__main__':
    main()
