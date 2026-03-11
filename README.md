# Freelancehunt Telegram Notifications Bot 🔔

Telegram-бот для миттєвого отримання сповіщень про нові проєкти з платформи Freelancehunt.com.

## 🚀 Можливості

* Моніторинг API Freelancehunt щохвилини.
* Миттєві сповіщення у Telegram із зазначенням назви, бюджету та необхідних навичок.
* Inline-кнопка для швидкого переходу до проєкту на сайті.
* Система підписок для користувачів (команди `/subscribe` та `/unsubscribe`).
* Безпечне зберігання токенів через `.env`.

## 📋 Вимоги

* Python 3.8+
* API токен [Freelancehunt](https://freelancehunt.com/profile/api)
* Токен Telegram-бота (від [@BotFather](https://t.me/BotFather))

## 🛠 Встановлення та запуск

1. **Клонуйте репозиторій:**
```bash
git clone https://github.com/pqxq/FH-Telegram-Notif-Bot.git
cd FH-Telegram-Notif-Bot

```


2. **Встановіть залежності:**
```bash
pip install -r requirements.txt

```


3. **Налаштуйте змінні оточення:**
Створіть файл `.env` у кореневій папці проєкту (або скопіюйте з `.env.example`):
```env
FH_API_TOKEN=ваш_токен_від_freelancehunt
TG_BOT_TOKEN=ваш_токен_від_telegram_бота

```


4. **Запустіть бота:**
```bash
python3 bot.py

```

## 📜 Ліцензія

Цей проєкт поширюється за ліцензією MIT. Ви можете вільно використовувати та модифікувати його.
