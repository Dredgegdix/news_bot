import requests
from telebot import *
import sqlite3

api_key = "a108f69fc1624baf88746656561d79de"
token = '8452321725:AAGu2ejVvC3TpEin_6FiNoEo7oX8Pftp_rw'

bot = telebot.TeleBot(token)
isLoad = True
news_number = 0

@bot.message_handler(commands=['start'])
def start(message):
    markup = types.InlineKeyboardMarkup()
    markup.add(types.InlineKeyboardButton("Get news", callback_data='get_news'))
    bot.send_message(message.chat.id, "Welcome " + message.from_user.first_name + "!", reply_markup=markup)

@bot.callback_query_handler(func=lambda call: True)
def get_news(call):
    if call.data == 'get_news':
        while isLoad:
            getApi(call.message)
            time.sleep(7200)

def getApi(message):
    try:
        url = " https://api.worldnewsapi.com/top-news?source-country=ru&category=politic&language=ru&date=2025-01-19"
        headers = {'x-api-key': api_key}
        response = requests.get(url, headers=headers)
        if response.status_code == 200:
            data = response.json()
            title = data['top_news'][news_number]['news'][news_number]['title'][:500]
            text = data['top_news'][news_number]['news'][news_number]['text'][:500]
            image_url = data['top_news'][news_number]['news'][news_number]['image']
            id_news = data['top_news'][news_number]['news'][news_number]['id']
            answer = '<strong>' + title + '</strong>' + '\n' + text
            database = sqlite3.connect('database_news.db')
            cursor = database.cursor()
            cursor.execute("""CREATE TABLE IF NOT EXISTS news (
                                id INTEGER PRIMARY KEY AUTOINCREMENT,
                                id_news INTEGER UNIQUE,
                                title TEXT,
                                text TEXT,
                                image_url TEXT)""")
            cursor.execute("INSERT INTO news (id_news, title, text, image_url) VALUES (?, ?, ?, ?)", (id_news, title, text, image_url))
            database.commit()
            cursor.execute("SELECT * FROM news")
            cursor.close()
            database.close()
            bot.send_photo(message.chat.id, image_url, caption=answer, parse_mode='HTML')
        else:
            bot.send_message(message.chat.id, "Sorry, we couldn't find answer by that question1 " + str(response.status_code))
    except Exception as e:
        if str(e) == 'list index out of range':
            bot.send_message(message.chat.id, "Sorry, we couldn't find answer by that question2")
        elif str(e) == 'UNIQUE constraint failed: news.id_news':
            bot.send_message(message.chat.id, "Sorry, the ID number is already in use")
        else:
            bot.send_message(message.chat.id, 'Error: ' + str(e))

bot.polling(none_stop=True)