import logging
import requests
import json
import time
import random

# КОНФИГУРАЦИЯ
BOT_TOKEN = "7658423318:AAFaV2b-febb5cVmJ-CRetfthJZ8pOs7Sp0"
ADMIN_IDS = [811688970]
ADMIN_CHANNEL = "admlistmant.t.me"
PRIVACY_POLICY_URL = "https://telegra.ph/POLITIKA-KONFIDENCIALNOSTI--DARKMOON-11-09"

# Хранилище принявших политику
accepted_users = {}

# КУРСЫ ВАЛЮТ (примерные)
EXCHANGE_RATES = {
    "USD": 1.0,
    "RUB": 90.0,
    "UAH": 38.0
}

# Функция цензуры только запрещенных слов
def censor_text(text):
    censored_words = {
        # Наркотические вещества
        "мефедрон": "M3ФЕДРОН",
        "кокаин": "К0КАИН", 
        "амфетамин": "АМФ3ТАМИН",
        "метамфетамин": "М3ТАМФ3ТАМИН",
        "героин": "Г3РОИН",
        "гашиш": "ГАШИШ",
        "марихуана": "МАРИХУАНА",
        "конопля": "К0НОПЛЯ",
        "травка": "ТРАВКА",
        "шишки": "ШИШКИ", 
        "бошка": "Б0ШКА",
        "лсд": "ЛСД",
        "мдма": "МДМА",
        "экстази": "3КСТАЗИ",
        "псилоцибин": "ПСИЛ0ЦИБИН",
        "дмт": "ДМТ",
        "кодеин": "К0Д3ИН",
        "трамадол": "ТРАМАД0Л",
        "оксикодон": "0КСИК0Д0Н",
        "морфин": "М0РФИН",
        "ксанакс": "КСАНАКС",
        "валлиум": "ВАЛЛИУМ",
        "лирика": "ЛИРИКА",
        "спайс": "СПАЙС",
        "соль": "С0ЛЬ",
        "скорость": "СК0Р0СТЬ",
        "порошок": "П0Р0Ш0К",
        "кристалл": "КРИСТАЛЛ",
        "марка": "МАРКА",
        "таблетки": "ТАБЛЕТКИ",
        "грибы": "ГРИБЫ",
        "химка": "ХИМКА",
        "альфа": "АЛЬФА",
        "пвп": "ПВП",
        
        # Действия
        "купить": "КУПИТЬ",
        "продать": "ПРОДАТЬ",
        "доставка": "Д0СТАВКА",
        "закладка": "ЗАКЛАДКА",
        "клад": "КЛАД",
        "закладки": "ЗАКЛАДКИ",
        "наркотик": "НАРК0ТИК",
        "наркотики": "НАРК0ТИКИ",
        "наркота": "НАРК0ТА",
        "дурь": "ДУРЬ",
        "вещество": "В3ЩЕСТВ0",
        "порошок": "П0Р0Ш0К",
        "кристаллы": "КРИСТАЛЛЫ",
        "таблы": "ТАБЛЫ",
        "миксы": "МИКСЫ",
        "реагент": "Р3АГ3НТ",
        "прекурсор": "ПР3КУРС0Р",
        "химия": "ХИМИЯ"
    }
    
    censored_text = text
    for word, censored in censored_words.items():
        censored_text = censored_text.replace(word, censored)
        censored_text = censored_text.replace(word.upper(), censored)
        censored_text = censored_text.replace(word.capitalize(), censored)
    
    return censored_text

# ГИГАНТСКИЙ АССОРТИМЕНТ (только запретки цензура)
ASSORTMENT = {
    # КАННАБИС
    "weed_afghan": {"name": "Гашиш Афганский", "price_usd": 8, "category": "cannabis"},
    "weed_maroc": {"name": "Гашиш Марокканский", "price_usd": 10, "category": "cannabis"},
    "weed_skunk": {"name": "Скаунк #1", "price_usd": 12, "category": "cannabis"},
    "weed_white_widow": {"name": "Вайт Вайдов", "price_usd": 15, "category": "cannabis"},
    "weed_ak47": {"name": "АК-47", "price_usd": 14, "category": "cannabis"},
    "weed_amnesia": {"name": "Амнезия Хейз", "price_usd": 16, "category": "cannabis"},
    "weed_northern": {"name": "Нортерн Лайтс", "price_usd": 13, "category": "cannabis"},
    
    # СТИМУЛЯТОРЫ
    "speed_paste": {"name": censor_text("Спид Паста"), "price_usd": 25, "category": "stimulants"},
    "speed_crystal": {"name": censor_text("Спид Кристалл"), "price_usd": 35, "category": "stimulants"},
    "coke_peruvian": {"name": censor_text("Кокаин Перуанский"), "price_usd": 80, "category": "stimulants"},
    "coke_colombian": {"name": censor_text("Кокаин Колумбийский"), "price_usd": 90, "category": "stimulants"},
    "meth_crystal": {"name": censor_text("Мет Кристалл"), "price_usd": 45, "category": "stimulants"},
    
    # ЭЙФОРИЯ
    "mdma_pills": {"name": censor_text("МДМА Таблетки"), "price_usd": 15, "category": "euphoria"},
    "mdma_crystal": {"name": censor_text("МДМА Кристалл"), "price_usd": 40, "category": "euphoria"},
    "mephedrone": {"name": censor_text("Мефедрон"), "price_usd": 30, "category": "euphoria"},
    "alpha_pvp": {"name": censor_text("Альфа-ПВП"), "price_usd": 35, "category": "euphoria"},
    
    # ПСИХЕДЕЛИКИ
    "lsd_200": {"name": censor_text("ЛСД 200mcg"), "price_usd": 10, "category": "psychedelics"},
    "lsd_250": {"name": censor_text("ЛСД 250mcg"), "price_usd": 12, "category": "psychedelics"},
    "shrooms_liberty": {"name": censor_text("Грибы Либерти"), "price_usd": 20, "category": "psychedelics"},
    "shrooms_golden": {"name": censor_text("Грибы Голден Тичер"), "price_usd": 25, "category": "psychedelics"},
    "dmt": {"name": censor_text("ДМТ"), "price_usd": 50, "category": "psychedelics"},
    
    # ДИЗАЙНЕРСКИЕ
    "2cb": {"name": "2C-B", "price_usd": 20, "category": "designer"},
    "nbome": {"name": "25I-NBOME", "price_usd": 15, "category": "designer"},
    
    # ФАРМА
    "oxycodone": {"name": censor_text("Оксикодон"), "price_usd": 30, "category": "pharma"},
    "xanax": {"name": censor_text("Ксанакс"), "price_usd": 5, "category": "pharma"},
    "valium": {"name": censor_text("Валиум"), "price_usd": 3, "category": "pharma"},
    "tramadol": {"name": censor_text("Трамадол"), "price_usd": 2, "category": "pharma"},
}

CATEGORIES = {
    "cannabis": "КАННАБИС",
    "stimulants": censor_text("СТИМУЛЯТОРЫ"), 
    "euphoria": censor_text("ЭЙФОРИЯ"),
    "psychedelics": censor_text("ПСИХЕДЕЛИКИ"),
    "designer": "ДИЗАЙНЕРСКИЕ",
    "pharma": "ФАРМА"
}

# Генератор зеркал без API
def generate_mirror():
    """Генерация случайного зеркала без API"""
    domains = ["telegram.org", "t.me", "telegram.dog", "telesco.pe"]
    subdomains = ["shop", "dark", "moon", "darkmoon", "store", "bot"]
    
    domain = random.choice(domains)
    subdomain = random.choice(subdomains)
    random_id = ''.join(random.choices('abcdefghijklmnopqrstuvwxyz1234567890', k=8))
    
    return f"https://{subdomain}{random_id}.{domain}"

# Хранилище зеркал
mirrors = {}

def get_price_in_currency(price_usd, currency):
    return round(price_usd * EXCHANGE_RATES[currency], 2)

def create_keyboard(buttons):
    keyboard = []
    for row in buttons:
        keyboard_row = []
        for button in row:
            if isinstance(button, tuple):
                text, callback = button
                keyboard_row.append({"text": text, "callback_data": callback})
            else:
                text, url = button
                keyboard_row.append({"text": text, "url": url})
        keyboard.append(keyboard_row)
    return {"inline_keyboard": keyboard}

def send_message(chat_id, text, reply_markup=None, disable_preview=True):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    payload = {
        "chat_id": chat_id,
        "text": text,
        "parse_mode": "HTML",
        "disable_web_page_preview": disable_preview
    }
    
    if reply_markup:
        payload["reply_markup"] = json.dumps(reply_markup)
    
    try:
        response = requests.post(url, json=payload)
        return response.json()
    except Exception as e:
        print(f"Ошибка отправки сообщения: {e}")
        return None

def edit_message(chat_id, message_id, text, reply_markup=None, disable_preview=True):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/editMessageText"
    payload = {
        "chat_id": chat_id,
        "message_id": message_id,
        "text": text,
        "parse_mode": "HTML",
        "disable_web_page_preview": disable_preview
    }
    
    if reply_markup:
        payload["reply_markup"] = json.dumps(reply_markup)
    
    try:
        response = requests.post(url, json=payload)
        return response.json()
    except Exception as e:
        print(f"Ошибка редактирования сообщения: {e}")
        return None

def answer_callback_query(callback_query_id, text=None, show_alert=False):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/answerCallbackQuery"
    payload = {
        "callback_query_id": callback_query_id
    }
    
    if text:
        payload["text"] = text
    if show_alert:
        payload["show_alert"] = True
    
    try:
        response = requests.post(url, json=payload)
        return response.json()
    except Exception as e:
        print(f"Ошибка ответа на callback: {e}")
        return None

def is_admin(user_id):
    return user_id in ADMIN_IDS

def has_accepted_privacy(user_id):
    return accepted_users.get(user_id, False)

def handle_privacy_policy(chat_id, user_id):
    text = f"""
<b>ПОЛИТИКА КОНФИДЕНЦИАЛЬНОСТИ</b>

Для использования бота DARKMOON SHOP вам необходимо принять нашу политику конфиденциальности.

Мы гарантируем:
• Анонимность всех операций
• Защиту ваших персональных данных
• Безопасность транзакций
• Конфиденциальность переписки

<u>Полный текст политики конфиденциальности:</u>
{PRIVACY_POLICY_URL}

Для продолжения работы с ботом необходимо принять условия.
"""
    
    keyboard = create_keyboard([
        [("ПРИНЯТЬ ПОЛИТИКУ", "accept_privacy")],
        [("ПРОЧИТАТЬ ПОЛИТИКУ", PRIVACY_POLICY_URL)],
        [("ОТКЛОНИТЬ", "reject_privacy")]
    ])
    
    # ОТКЛЮЧАЕМ ПРЕДПРОСМОТР ДЛЯ ПОЛИТИКИ КОНФИДЕНЦИАЛЬНОСТИ
    send_message(chat_id, text, keyboard, disable_preview=True)

def handle_start(chat_id, user_id, message_id=None):
    # Проверяем принял ли пользователь политику
    if not has_accepted_privacy(user_id):
        handle_privacy_policy(chat_id, user_id)
        return
    
    text = """
<b>DARKMOON SHOP</b>

Гигантский ассортимент
Самые низкие цены
Работа по всему СНГ

Цены в USD/RUB/UAH
Приватные закладки 24/7
Гарантия качества

Выберите раздел:
"""
    
    keyboard = create_keyboard([
        [("КАННАБИС", "category_cannabis")],
        [(censor_text("СТИМУЛЯТОРЫ"), "category_stimulants")],
        [(censor_text("ЭЙФОРИЯ"), "category_euphoria")],
        [(censor_text("ПСИХЕДЕЛИКИ"), "category_psychedelics")],
        [("ДИЗАЙНЕРСКИЕ", "category_designer"), ("ФАРМА", "category_pharma")],
        [("СВЯЗЬ С АДМИНИСТРАЦИЕЙ", "contact_admin")],
        [("ЗЕРКАЛА", "mirrors")] if is_admin(user_id) else []
    ])
    
    if message_id:
        edit_message(chat_id, message_id, text, keyboard)
    else:
        send_message(chat_id, text, keyboard)

def handle_privacy_accept(chat_id, message_id, user_id):
    # Сохраняем что пользователь принял политику
    accepted_users[user_id] = True
    
    text = """
✅ <b>Политика конфиденциальности принята</b>

Спасибо! Теперь вы можете пользоваться всеми функциями бота DARKMOON SHOP.

Ваши данные защищены, все операции анонимны.
"""
    
    keyboard = create_keyboard([
        [("ПЕРЕЙТИ В МАГАЗИН", "back_to_categories")]
    ])
    
    edit_message(chat_id, message_id, text, keyboard)

def handle_privacy_reject(chat_id, message_id, user_id):
    text = """
❌ <b>Доступ запрещен</b>

Для использования бота DARKMOON SHOP необходимо принять политику конфиденциальности.

Вы можете вернуться и принять условия в любое время, отправив команду /start
"""
    
    edit_message(chat_id, message_id, text)

def handle_category(chat_id, message_id, category):
    if not has_accepted_privacy(chat_id):
        handle_privacy_policy(chat_id, chat_id)
        return
        
    category_key = category.replace("category_", "")
    category_name = CATEGORIES[category_key]
    
    items = {k: v for k, v in ASSORTMENT.items() if v["category"] == category_key}
    
    text = f"<b>{category_name}</b>\n\n"
    
    buttons = []
    for item_id, item in items.items():
        price_usd = item["price_usd"]
        price_rub = get_price_in_currency(price_usd, "RUB")
        price_uah = get_price_in_currency(price_usd, "UAH")
        
        item_text = f"{item['name']} - ${price_usd} / {price_rub}₽ / {price_uah}₴"
        buttons.append([(item_text, f"item_{item_id}")])
    
    buttons.append([("НАЗАД К РАЗДЕЛАМ", "back_to_categories")])
    
    keyboard = create_keyboard(buttons)
    edit_message(chat_id, message_id, text, keyboard)

def handle_item(chat_id, message_id, item_id):
    if not has_accepted_privacy(chat_id):
        handle_privacy_policy(chat_id, chat_id)
        return
        
    item = ASSORTMENT[item_id]
    price_usd = item["price_usd"]
    price_rub = get_price_in_currency(price_usd, "RUB")
    price_uah = get_price_in_currency(price_usd, "UAH")
    
    text = f"""
<b>{item['name']}</b>

Цены:
USD: ${price_usd}
RUB: {price_rub}₽
UAH: {price_uah}₴

Минимальный заказ: $50
Доставка: 24-48 часов
Гарантия: 100%

Для заказа свяжитесь с администрацией
"""
    
    keyboard = create_keyboard([
        [("СВЯЗЬ С АДМИНИСТРАЦИЕЙ", f"contact_admin_item_{item_id}")],
        [("НАЗАД К РАЗДЕЛАМ", "back_to_categories")]
    ])
    
    edit_message(chat_id, message_id, text, keyboard)

def handle_contact_admin(chat_id, message_id, item_id=None):
    if not has_accepted_privacy(chat_id):
        handle_privacy_policy(chat_id, chat_id)
        return
        
    if item_id:
        item = ASSORTMENT[item_id]
        item_text = f" по товару: {item['name']}"
    else:
        item_text = ""
    
    text = f"""
<b>СВЯЗЬ С АДМИНИСТРАЦИЕЙ</b>

Для заказа{item_text} или по любым вопросам:

{ADMIN_CHANNEL}

Укажите:
- Выбранный товар
- Город доставки
- Способ оплаты

Оператор ответит в течение 15 минут
"""
    
    keyboard = create_keyboard([
        [("ПЕРЕЙТИ В КАНАЛ", ADMIN_CHANNEL)],
        [("НАЗАД К РАЗДЕЛАМ", "back_to_categories")]
    ])
    
    edit_message(chat_id, message_id, text, keyboard)

def handle_mirrors(chat_id, message_id, user_id):
    if not is_admin(user_id):
        answer_callback_query(user_id, "Доступ запрещен!", True)
        return
    
    text = "<b>УПРАВЛЕНИЕ ЗЕРКАЛАМИ</b>\n\n"
    
    # Автоматически генерируем 3 зеркала при первом заходе
    if not mirrors:
        for i in range(3):
            mirror_url = generate_mirror()
            mirrors[mirror_url] = time.time()
    
    if mirrors:
        text += "Активные зеркала (24 часа):\n"
        for mirror_url, created_time in mirrors.items():
            hours_ago = int((time.time() - created_time) / 3600)
            text += f"• {mirror_url} ({24-hours_ago}ч осталось)\n"
    else:
        text += "Нет активных зеркал\n"
    
    keyboard = create_keyboard([
        [("СОЗДАТЬ НОВОЕ ЗЕРКАЛО", "create_mirror")],
        [("ОБНОВИТЬ ВСЕ ЗЕРКАЛА", "refresh_mirrors")],
        [("НАЗАД", "back_to_categories")]
    ])
    
    edit_message(chat_id, message_id, text, keyboard)

def handle_create_mirror(chat_id, message_id, user_id):
    if not is_admin(user_id):
        answer_callback_query(user_id, "Доступ запрещен!", True)
        return
    
    mirror_url = generate_mirror()
    mirrors[mirror_url] = time.time()
    
    text = f"<b>ЗЕРКАЛО СОЗДАНО</b>\n\n{mirror_url}\n\nСсылка активна 24 часа"
    
    keyboard = create_keyboard([
        [("СОЗДАТЬ ЕЩЕ", "create_mirror")],
        [("ВЕРНУТЬСЯ К ЗЕРКАЛАМ", "mirrors")],
        [("НАЗАД К РАЗДЕЛАМ", "back_to_categories")]
    ])
    
    edit_message(chat_id, message_id, text, keyboard)

def handle_refresh_mirrors(chat_id, message_id, user_id):
    if not is_admin(user_id):
        answer_callback_query(user_id, "Доступ запрещен!", True)
        return
    
    # Очищаем старые зеркала и создаем новые
    mirrors.clear()
    for i in range(3):
        mirror_url = generate_mirror()
        mirrors[mirror_url] = time.time()
    
    text = "<b>ВСЕ ЗЕРКАЛА ОБНОВЛЕНЫ</b>\n\nСоздано 3 новых зеркала на 24 часа"
    
    keyboard = create_keyboard([
        [("СОЗДАТЬ ЕЩЕ", "create_mirror")],
        [("ПОСМОТРЕТЬ ЗЕРКАЛА", "mirrors")],
        [("НАЗАД К РАЗДЕЛАМ", "back_to_categories")]
    ])
    
    edit_message(chat_id, message_id, text, keyboard)

def handle_callback(update):
    callback_query = update.get("callback_query", {})
    chat_id = callback_query["message"]["chat"]["id"]
    message_id = callback_query["message"]["message_id"]
    user_id = callback_query["from"]["id"]
    data = callback_query["data"]
    callback_id = callback_query["id"]
    
    answer_callback_query(callback_id)
    
    if data == "accept_privacy":
        handle_privacy_accept(chat_id, message_id, user_id)
    elif data == "reject_privacy":
        handle_privacy_reject(chat_id, message_id, user_id)
    elif data == "back_to_categories":
        handle_start(chat_id, user_id, message_id)
    elif data.startswith("category_"):
        handle_category(chat_id, message_id, data)
    elif data.startswith("item_"):
        item_id = data.replace("item_", "")
        handle_item(chat_id, message_id, item_id)
    elif data == "contact_admin":
        handle_contact_admin(chat_id, message_id)
    elif data.startswith("contact_admin_item_"):
        item_id = data.replace("contact_admin_item_", "")
        handle_contact_admin(chat_id, message_id, item_id)
    elif data == "mirrors":
        handle_mirrors(chat_id, message_id, user_id)
    elif data == "create_mirror":
        handle_create_mirror(chat_id, message_id, user_id)
    elif data == "refresh_mirrors":
        handle_refresh_mirrors(chat_id, message_id, user_id)

def handle_message(update):
    message = update.get("message", {})
    chat_id = message["chat"]["id"]
    user_id = message["from"]["id"]
    text = message.get("text", "")
    
    if text.startswith("/start"):
        handle_start(chat_id, user_id)

def get_updates(offset=None):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/getUpdates"
    params = {"timeout": 30}
    if offset:
        params["offset"] = offset
    
    try:
        response = requests.get(url, params=params)
        return response.json()
    except Exception as e:
        print(f"Ошибка получения обновлений: {e}")
        return None

def main():
    offset = None
    print("DARKMOON SHOP BOT ЗАПУЩЕН")
    
    while True:
        try:
            result = get_updates(offset)
            if result and result.get("ok"):
                updates = result["result"]
                for update in updates:
                    offset = update["update_id"] + 1
                    
                    if "callback_query" in update:
                        handle_callback(update)
                    elif "message" in update:
                        handle_message(update)
            
            time.sleep(1)
        except Exception as e:
            print(f"Ошибка в основном цикле: {e}")
            time.sleep(5)

if __name__ == "__main__":
    main()