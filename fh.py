import requests
import time
import telebot
import threading
import json
import os
import logging
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton
from dotenv import load_dotenv

# Завантаження змінних оточення з файлу .env
load_dotenv()

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

FH_API_TOKEN = os.getenv('FH_API_TOKEN')
TG_BOT_TOKEN = os.getenv('TG_BOT_TOKEN')

FH_API_URL = 'https://api.freelancehunt.com/v2/projects'
# Шлях до файлу підписників відносно поточної директорії
SUBSCRIBERS_FILE = os.path.join(os.path.dirname(__file__), 'subscribers.json')

bot = telebot.TeleBot(TG_BOT_TOKEN)

def load_subscribers():
    if os.path.exists(SUBSCRIBERS_FILE):
        with open(SUBSCRIBERS_FILE, 'r') as f:
            return set(json.load(f))
    return set()

def save_subscribers(subs):
    with open(SUBSCRIBERS_FILE, 'w') as f:
        json.dump(list(subs), f)

subscribers = load_subscribers()

@bot.message_handler(commands=['start'])
def start_command(message):
    chat_id = message.chat.id
    text = (
        "👋 <b>Вітаю у Freelancehunt Monitor!</b>\n\n"
        "Я буду миттєво надсилати вам нові проєкти.\n\n"
        "📌 <b>Команди:</b>\n"
        "🟢 /subscribe — Почати отримувати проєкти\n"
        "🔴 /unsubscribe — Зупинити розсилку\n"
        "ℹ️ /help — Довідка"
    )
    bot.send_message(chat_id, text, parse_mode='HTML')

@bot.message_handler(commands=['help'])
def help_command(message):
    text = (
        "🛠 <b>Довідка:</b>\n\n"
        "Бот перевіряє платформу щохвилини.\n"
        "Якщо ви підписані, ви першими отримаєте сповіщення про нове замовлення."
    )
    bot.send_message(message.chat.id, text, parse_mode='HTML')

@bot.message_handler(commands=['subscribe'])
def subscribe_command(message):
    chat_id = message.chat.id
    subscribers.add(chat_id)
    save_subscribers(subscribers)
    bot.send_message(chat_id, "✅ <b>Ви успішно підписалися!</b> Очікуйте на нові проєкти.", parse_mode='HTML')

@bot.message_handler(commands=['unsubscribe', 'stop'])
def unsubscribe_command(message):
    chat_id = message.chat.id
    if chat_id in subscribers:
        subscribers.remove(chat_id)
        save_subscribers(subscribers)
    bot.send_message(chat_id, "❌ <b>Ви відписалися.</b> Сповіщення більше не надходитимуть.", parse_mode='HTML')

def get_latest_projects():
    headers = {'Authorization': f'Bearer {FH_API_TOKEN}'}
    try:
        response = requests.get(FH_API_URL, headers=headers, timeout=10)
        response.raise_for_status()
        return response.json().get('data', [])
    except Exception as e:
        logging.error(f"Помилка API: {e}")
        return []

def check_projects_loop():
    seen_projects = set()
    logging.info("Ініціалізація бази проєктів...")
    initial_projects = get_latest_projects()
    for p in initial_projects:
        seen_projects.add(p['id'])
    logging.info(f"Завантажено {len(seen_projects)} проєктів.")

    while True:
        time.sleep(60)
        projects = get_latest_projects()
        
        for p in reversed(projects):
            project_id = p['id']
            if project_id not in seen_projects:
                attr = p['attributes']
                title = attr.get('name', 'Без назви')
                budget_info = attr.get('budget')
                skills_data = attr.get('skills', [])
                
                if budget_info:
                    budget = f"{budget_info.get('amount')} {budget_info.get('currency')}"
                else:
                    budget = "Договірний"
                    
                skills = ", ".join([skill.get('name', '') for skill in skills_data])
                if not skills:
                    skills = "Не вказано"
                    
                link = p.get('links', {}).get('self', {}).get('web', '')
                
                msg = (
                    f"🆕 <b>Нове замовлення!</b>\n\n"
                    f"📌 <b>{title}</b>\n\n"
                    f"💰 <b>Бюджет:</b> {budget}\n"
                    f"🛠 <b>Навички:</b> <i>{skills}</i>"
                )
                
                markup = InlineKeyboardMarkup()
                if link:
                    markup.add(InlineKeyboardButton(text="Відгукнутися на проєкт 🚀", url=link))
                
                for chat_id in list(subscribers):
                    try:
                        bot.send_message(chat_id, msg, parse_mode='HTML', reply_markup=markup, disable_web_page_preview=True)
                    except Exception as e:
                        logging.error(f"Помилка відправки ({chat_id}): {e}")
                
                seen_projects.add(project_id)

if __name__ == '__main__':
    threading.Thread(target=check_projects_loop, daemon=True).start()
    while True:
        try:
            bot.polling(none_stop=True, timeout=90)
        except Exception as e:
            logging.error(f"Помилка polling: {e}")
            time.sleep(5)
