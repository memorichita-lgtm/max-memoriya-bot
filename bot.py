import asyncio
import os
import urllib.request
import uvicorn
from fastapi import FastAPI
from maxapi import Bot, Dispatcher, F
from maxapi.types import MessageCreated, MessageCallback, Command, BotStarted, InputMediaBuffer
from maxapi.types.attachments.buttons import CallbackButton, LinkButton
from maxapi.utils.inline_keyboard import InlineKeyboardBuilder
from maxapi.enums.parse_mode import ParseMode
from maxapi.webhook.fastapi import FastAPIMaxWebhook

# ========== НАСТРОЙКА ==========
bot = Bot(token=os.environ.get("MAX_BOT_TOKEN"))
dp = Dispatcher()

MAX_LINK = "https://max.ru/u/f9LHodD0cOKw8664HFnGV4E6rpKfUKHogcDZOR2d61_5GEmJ4kx-xsEp8_E"
SITE = "zabmemory.ru"
PHONE = "+7-924-296-88-66"

# ========== ДАННЫЕ: КУРСЫ ==========
courses = {
    "course_reading": {
        "title": "0-ступень. Обучение чтению. Подготовка к школе",
        "text": (
            "📖 <b>ОБУЧЕНИЕ ЧТЕНИЮ. ПОДГОТОВКА К ШКОЛЕ (5,5–7 лет)</b>\n\n"
            "Комплексная подготовка к школе: учим читать, считать, готовим руку к письму, развиваем память, внимание и логику.\n\n"
            "<b>Формат:</b> мини-группы до 6 человек, 60 минут, 2 раза в неделю.\n"
            "<b>Длительность:</b> 36 занятий.\n\n"
            "<b>Стоимость:</b>\n"
            "• Разовое занятие — 600 ₽\n"
            "• Абонемент на 4 занятия — 2200 ₽\n"
            "• Абонемент на 8 занятий — 4400 ₽\n"
            "• Скидка 20% для двух детей из одной семьи\n\n"
            "📞 Запись: +7-924-296-88-66\n"
            "🌐 <a href=\"https://zabmemory.ru/obuchenie-chteniyu-razvitie-pamyati-vnimaniya-i-myshleniya\">Подробнее о курсе</a>"
        ),
    },
    "course_otlichnik": {
        "title": "I,II,III-ступени. Отличник (6–12 лет)",
        "text": (
            "⚡ <b>ОТЛИЧНИК (6–12 лет)</b>\n\n"
            "<b>Полное название: «Техника эффективного чтения. Тренировка памяти, внимания и мышления»</b>\n\n"
            "<b>Следующая ступень после курса «Обучение чтению»</b>\n\n"
            "Это не просто скорочтение, а комплексная тренировка мозга:\n"
            "— понимание текста с первого раза\n"
            "— память и внимание\n"
            "— пересказ и структурирование информации\n"
            "— скорость чтения без потери смысла\n\n"
            "<b>Формат:</b> мини-группы до 6 человек, 90 минут, 2–3 раза в неделю.\n"
            "<b>3 ступени</b> — можно присоединиться в любой момент.\n\n"
            "<b>Стоимость:</b>\n"
            "• Разовое занятие — 700 ₽\n"
            "• Абонемент на 4 занятия — 2600 ₽\n"
            "• Абонемент на 8 занятий — 5200 ₽\n"
            "• При оплате всего курса — скидка 20%\n"
            "• Скидка 20% для двух детей из одной семьи\n\n"
            "📞 Запись: +7-924-296-88-66\n"
            "🌐 <a href=\"https://zabmemory.ru/tehnika-effektivnogo-chteniya-trenirovka-pamyati-vnimaniya-i-myshleniya\">Подробнее о курсе</a>"
        ),
    },
    "course_superpamyat": {
        "title": "IV-ступень. Суперпамять (12–18 лет)",
        "text": (
            "🧠 <b>СУПЕРПАМЯТЬ (12–18 лет)</b>\n\n"
            "<b>Курс для подростков и подготовки к экзаменам</b>\n\n"
            "Тренировка всех видов памяти на основе мнемотехники, работа с текстом, устный счёт, гармонизация полушарий.\n\n"
            "<b>Результат:</b> информация усваивается с первого раза, меньше времени на домашку, уверенность на экзаменах.\n\n"
            "<b>Формат:</b> мини-группы до 6 человек, 90 минут, 2 раза в неделю.\n"
            "<b>Длительность:</b> 25 занятий (3 месяца).\n\n"
            "<b>Стоимость:</b>\n"
            "• Разовое занятие — 700 ₽\n"
            "• Абонемент на 4 занятия — 2600 ₽\n"
            "• Абонемент на 8 занятий — 5200 ₽\n"
            "• При оплате всего курса — скидка 20%\n"
            "• Скидка 20% для двух детей из одной семьи\n\n"
            "📞 Запись: +7-924-296-88-66\n"
            "🌐 <a href=\"https://zabmemory.ru/superpamyat-trenirovka-pamyati-vnimaniya-i-myshleniya-podgotovka-k-ekzamenam\">Подробнее о курсе</a>"
        ),
    },
    "course_gramota": {
        "title": "Экспресс-курс Грамотность (3–5 классы)",
        "text": (
            "✍️ <b>ГРАМОТНОСТЬ (3–5 классы)</b>\n\n"
            "<b>Экспресс-курс по русскому языку</b>\n\n"
            "Не зубрёжка правил, а игры и упражнения, которые учат чувствовать язык.\n\n"
            "<b>Результат:</b> количество ошибок в диктантах снижается в 3–10 раз.\n"
            "<b>2 ступени</b> — 1 ступень для начинающих, 2 ступень для тех, кто уже прошёл первую.\n\n"
            "<b>Формат:</b> всего 16 занятий, мини-группы до 7 человек, 60 минут, 2 раза в неделю (выходные).\n"
            "<b>Длительность:</b> 16 занятий (1 месяц).\n\n"
            "<b>Стоимость:</b>\n"
            "• Абонемент на 4 занятия — 2200 ₽\n"
            "• Абонемент на 8 занятий — 4400 ₽\n"
            "• Скидка 20% для двух детей из одной семьи\n\n"
            "📞 Запись: +7-924-296-88-66\n"
            "🌐 <a href=\"https://zabmemory.ru/programma-gramotnost\">Подробнее о курсе</a>"
        ),
    },
    "course_matematika": {
        "title": "Экспресс-курс Математика (3–4 классы)",
        "text": (
            "➕ <b>МАТЕМАТИКА (3–4 классы)</b>\n\n"
            "<b>Экспресс-курс по решению задач</b>\n\n"
            "Учим не просто считать, а понимать задачи: находить слова-подсказки, делать краткую запись и выбирать верное действие.\n\n"
            "<b>Формат:</b> всего 16 занятий, мини-группы до 7 человек, 60 минут, 2 раза в неделю (выходные).\n"
            "<b>Длительность:</b> 16 занятий (1 месяц).\n\n"
            "<b>Стоимость:</b>\n"
            "• Разовое занятие — 550 ₽\n"
            "• Абонемент на 4 занятия — 2200 ₽\n"
            "• Абонемент на 8 занятий — 4400 ₽\n"
            "• Скидка 20% для двух детей из одной семьи\n\n"
            "📞 Запись: +7-924-296-88-66\n"
            "🌐 <a href=\"https://zabmemory.ru/programma-matematika\">Подробнее о курсе</a>"
        ),
    },
    "course_chistopisanie": {
        "title": "🖌 Чистописание (1–5 классы)",
        "text": (
            "🖌 <b>ЧИСТОПИСАНИЕ (1–5 классы)</b>\n\n"
            "<b>Курс красивого почерка</b>\n\n"
            "Постановка руки, отработка элементов букв, прописи и диктанты. Ребёнок учится писать аккуратно и без напряжения.\n\n"
            "<b>Результат:</b> красивый, разборчивый почерк, меньше ошибок из-за невнимательности, развитие мелкой моторики.\n\n"
            "<b>Формат:</b> мини-группы до 6 человек, 60 минут, 2 раза в неделю.\n"
            "<b>Длительность:</b> 40 занятий.\n\n"
            "<b>Стоимость:</b>\n"
            "• Разовое занятие — 600 ₽\n"
            "• Абонемент на 4 занятия — 2200 ₽\n"
            "• Скидка 20% для двух детей из одной семьи\n\n"
            "📞 Запись: +7-924-296-88-66\n"
            "🌐 <a href=\"https://zabmemory.ru/chistopisanie\">Подробнее о курсе</a>"
        ),
    },
    "course_logopediya": {
        "title": "🗣 Логопедия",
        "text": (
            "🗣 <b>ЛОГОПЕДИЯ</b>\n\n"
            "<b>Индивидуальные занятия с логопедом и логопедом-дефектологом</b>\n\n"
            "🔹 <b>Логопед</b> — ул. Бутина, 28\n"
            "Индивидуальные занятия, 30 минут.\n"
            "Стоимость: <b>800 ₽</b> за занятие.\n"
            "+ логопедический массаж\n\n"
            "🔹 <b>Логопед-дефектолог</b> — ул. Красной звезды, 51а\n"
            "Индивидуальные занятия, 30 минут.\n"
            "Стоимость: <b>1200 ₽</b> за занятие.\n"
            "+ логопедический массаж\n\n"
            "📞 Запись: +7-924-296-88-66\n"
            "🌐 <a href=\"https://zabmemory.ru/logoped\">Подробнее о логопедии</a>"
        ),
    },
}

# ========== ДАННЫЕ: ПЕДАГОГИ ==========
teachers = {
       "teacher_karymova": {
        "title": "👩‍🏫 Карымова Анастасия Олеговна",
        "photo": "https://zabmemory.ru/d/photo_5867360763465371629_w.jpg",
        "text": (
            "👩‍🏫 <b>Карымова Анастасия Олеговна</b>\n\n"
            "<b>Ведущий методист центра</b>\n\n"
            "🎓 Образование: школа с золотой медалью, два высших образования с красным дипломом (Читинская медакадемия и АБиУС, педагог дополнительного образования).\n\n"
            "💼 Опыт: в центре с 2015 года, более 1000 выпускников.\n\n"
            "📚 Ведёт: «Обучение чтению», «Отличник», «Грамотность».\n\n"
            "❤️ Принцип: «Уважительное отношение к ребёнку — ключ к его будущим успехам».\n\n"
            "🌐 <a href=\"https://zabmemory.ru\">Подробнее о педагоге</a>"
        ),
    },
    "teacher_rupisova": {
        "title": "👩‍🏫 Руписова Ольга Алексеевна",
        "photo": "https://zabmemory.ru/d/photo_6016029793696026286_w.jpg",
        "text": (
            "👩‍🏫 <b>Руписова Ольга Алексеевна</b>\n\n"
            "<b>Педагог-психолог</b>\n\n"
            "🎓 Образование: школа с золотой медалью, учится на психолого-педагогическом факультете ЗабГУ (идёт на красный диплом).\n\n"
            "📚 Ведёт: «Отличник», «Обучение чтению», «Чистописание».\n\n"
            "❤️ Прекрасно ладит с детьми, умеет найти подход и грамотно донести материал.\n\n"
            "🌐 <a href=\"https://zabmemory.ru\">Подробнее о педагоге</a>"
        ),
    },
    "teacher_ovchinnikova": {
        "title": "👩‍🏫 Овчинникова Елена Леонидовна",
        "photo": "https://zabmemory.ru/d/photo_6016236579191459400_w.jpg",
        "text": (
            "👩‍🏫 <b>Овчинникова Елена Леонидовна</b>\n\n"
            "<b>Логопед (ул. Бутина, 28)</b>\n\n"
            "🎓 Образование: серебряная медаль, два высших образования (филология + экономика), переподготовка «учитель-логопед» (2023).\n\n"
            "💼 Опыт: государственный детский сад, частные центры.\n\n"
            "❤️ Индивидуальный подход, разнообразные занятия, логопедический массаж."
        ),
    },
    "teacher_shelomikhina": {
        "title": "👩‍🏫 Шеломихина Алена Дмитриевна",
        "photo": "https://zabmemory.ru/d/frejm_1_8_1.jpg",
        "text": (
            "👩‍🏫 <b>Шеломихина Алена Дмитриевна</b>\n\n"
            "<b>Педагог центра</b>\n\n"
            "🎓 Образование: школа с золотой медалью, красный диплом Читинского педагогического колледжа.\n\n"
            "❤️ Доброта, терпение, любовь к детям. Активный образ жизни, путешествия.\n\n"
            "🌐 <a href=\"https://zabmemory.ru\">Подробнее о педагоге</a>"
        ),
    },
    "teacher_peshkova": {
        "title": "👩‍🏫 Пешкова Елизавета Денисовна",
        "photo": "https://zabmemory.ru/d/frejm_112.webp",
        "text": (
            "👩‍🏫 <b>Пешкова Елизавета Денисовна</b>\n\n"
            "<b>Педагог центра</b>\n\n"
            "🎓 Образование: красный диплом Читинского педагогического колледжа.\n\n"
            "❤️ Призвание — педагогика. Пример бабушки-педагога. «Высшая оценка для педагога — счастливые глаза ребёнка».\n\n"
            "🌐 <a href=\"https://zabmemory.ru\">Подробнее о педагоге</a>"
        ),
    },
}

# ========== ДАННЫЕ: О ЦЕНТРЕ ==========
about_text = (
    "🏫 <b>О ЦЕНТРЕ «МЕМОРИ-Я»</b>\n\n"
    "Центр развития памяти «Мемори-Я» в Чите — территория детского успеха.\n\n"
    "Мы верим, что каждый ребёнок гениален, а наша задача — развить и укрепить навыки.\n\n"
    "<b>Наши преимущества:</b>\n"
    "✅ Авторские методики\n"
    "✅ Полноценные уроки 60–90 минут\n"
    "✅ Мини-группы до 6 человек\n"
    "✅ Цены ниже среднерыночных\n"
    "✅ Педагоги с красными дипломами и золотыми медалями\n"
    "✅ Образовательная лицензия\n\n"
    "<b>Адреса:</b>\n"
    "📍 ул. Бутина, 28 (6 этаж, 49 каб.)\n"
    "📍 ул. Красной звезды, 51а (2 этаж, 226 каб.)\n\n"
    "📞 " + PHONE + "\n"
    "🌐 " + SITE
)

# ========== ДАННЫЕ: НОВОСТИ ==========
news_text = (
    "📰 <b>НОВОСТИ И АКЦИИ</b>\n\n"
    "🔹 <b>16 января</b> — старт «Обучения чтению» (группы 11:30 и 12:30)\n"
    "🔹 <b>16 января</b> — старт «Грамотности» 1 ступень (16:00) и 2 ступень (17:00)\n"
    "🔹 <b>«Отличник»</b> — продолжается набор, присоединиться можно в любой момент\n\n"
    "Следите за новостями — скоро будут новые анонсы!"
)

# ========== ДАННЫЕ: ОТЗЫВЫ ==========
reviews_text = (
    "⭐ <b>ОТЗЫВЫ РОДИТЕЛЕЙ</b>\n\n"
    "💬 <b>Юлия Николаевна, мама Софии:</b>\n"
    "«Ребёнок прошёл курс 1 ступени. Результаты улучшились в два раза. Обязательно придём на следующие курсы! Спасибо замечательному преподавателю Руписовой Ольге Алексеевне!»\n\n"
    "💬 <b>Людмила Николаевна, мама Ярославы:</b>\n"
    "«Выражаю благодарность Анастасии Олеговне за внимательное отношение и индивидуальный подход. Ярослава стала лучше читать и писать. Пишет почти без ошибок».\n\n"
    "💬 <b>Мама Павла:</b>\n"
    "«Раньше сын ненавидел писать. Сейчас сам садится за прописи и показывает мне свои успехи. Спасибо педагогам!»\n\n"
    "💬 <b>Татьяна Игоревна, мама Николая:</b>\n"
    "«У ребёнка совершенно не было желания читать, каждое домашнее задание давалось со слезами. После 1-ой ступени показатели по технике чтения стали лучше, стихи учит без проблем, стал внимательнее!»"
)

# ========== КНОПКИ ==========
def get_main_menu():
    builder = InlineKeyboardBuilder()
    builder.row(CallbackButton(text="📚 Курсы", payload="menu_courses"))
    builder.row(CallbackButton(text="👩‍🏫 Педагоги", payload="menu_teachers"))
    builder.row(CallbackButton(text="🏫 О центре", payload="menu_about"))
    builder.row(CallbackButton(text="📰 Новости и акции", payload="menu_news"))
    builder.row(CallbackButton(text="⭐ Отзывы", payload="menu_reviews"))
    builder.row(CallbackButton(text="📞 Контакты и запись", payload="menu_contacts"))
    return builder.as_markup()

def get_courses_menu():
    builder = InlineKeyboardBuilder()
    for key, course in courses.items():
        builder.row(CallbackButton(text=course["title"], payload=key))
    builder.row(CallbackButton(text="🏠 Главное меню", payload="main_menu"))
    return builder.as_markup()

def get_teachers_menu():
    builder = InlineKeyboardBuilder()
    for key, teacher in teachers.items():
        builder.row(CallbackButton(text=teacher["title"], payload=key))
    builder.row(CallbackButton(text="🏠 Главное меню", payload="main_menu"))
    return builder.as_markup()

# ========== ОБРАБОТЧИКИ ==========
@dp.bot_started()
async def on_bot_started(event: BotStarted):
    await event.bot.send_message(
        chat_id=event.chat_id,
        text=(
            "🦉 <b>Добро пожаловать в центр развития памяти «Мемори-Я»!</b>\n\n"
            "Здесь вы можете узнать о наших курсах, педагогах, новостях и записаться на пробное занятие.\n\n"
            "Выберите раздел:"
        ),
        parse_mode=ParseMode.HTML,
        attachments=[get_main_menu()]
    )

@dp.message_created(Command("start"))
async def start(event: MessageCreated):
    await event.message.answer(
        text=(
            "🦉 <b>Добро пожаловать в центр развития памяти «Мемори-Я»!</b>\n\n"
            "Выберите раздел:"
        ),
        parse_mode=ParseMode.HTML,
        attachments=[get_main_menu()]
    )

@dp.message_callback(F.callback.payload == "main_menu")
async def back_to_main(event: MessageCallback):
    await event.answer()
    await event.message.answer(
        text="Выберите раздел:",
        attachments=[get_main_menu()]
    )

@dp.message_callback(F.callback.payload == "menu_courses")
async def show_courses(event: MessageCallback):
    await event.answer()
    await event.message.answer(
        text="📚 <b>Наши курсы:</b>\n\nВыберите курс, чтобы узнать подробнее:",
        parse_mode=ParseMode.HTML,
        attachments=[get_courses_menu()]
    )

@dp.message_callback(F.callback.payload.in_(set(courses.keys())))
async def show_course(event: MessageCallback):
    await event.answer()
    course = courses[event.callback.payload]
    builder = InlineKeyboardBuilder()
    builder.row(CallbackButton(text="⬅️ К курсам", payload="menu_courses"))
    builder.row(CallbackButton(text="📞 Записаться", payload="menu_contacts"))
    builder.row(CallbackButton(text="🏠 Главное меню", payload="main_menu"))
    await event.message.answer(
        text=course["text"],
        parse_mode=ParseMode.HTML,
        attachments=[builder.as_markup()]
    )

@dp.message_callback(F.callback.payload == "menu_teachers")
async def show_teachers(event: MessageCallback):
    await event.answer()
    await event.message.answer(
        text="👩‍🏫 <b>Наши педагоги:</b>\n\nВыберите педагога, чтобы узнать подробнее:",
        parse_mode=ParseMode.HTML,
        attachments=[get_teachers_menu()]
    )

@dp.message_callback(F.callback.payload.in_(set(teachers.keys())))
async def show_teacher(event: MessageCallback):
    await event.answer()
    teacher = teachers[event.callback.payload]
    
    builder = InlineKeyboardBuilder()
    builder.row(CallbackButton(text="⬅️ К педагогам", payload="menu_teachers"))
    builder.row(CallbackButton(text="🏠 Главное меню", payload="main_menu"))
    markup = builder.as_markup()
    
    if "photo" in teacher:
        try:
            req = urllib.request.Request(teacher["photo"], headers={'User-Agent': 'Mozilla/5.0'})
            with urllib.request.urlopen(req, timeout=10) as response:
                image_bytes = response.read()
            
            photo_attachment = InputMediaBuffer(buffer=image_bytes, filename="photo.jpg")
            await event.message.answer(
                text=teacher["text"],
                parse_mode=ParseMode.HTML,
                attachments=[photo_attachment, markup]
            )
            return
        except Exception as e:
            print(f"Ошибка отправки фото: {e}")

    await event.message.answer(
        text=teacher["text"],
        parse_mode=ParseMode.HTML,
        attachments=[markup]
    )

@dp.message_callback(F.callback.payload == "menu_about")
async def show_about(event: MessageCallback):
    await event.answer()
    builder = InlineKeyboardBuilder()
    builder.row(CallbackButton(text="🏠 Главное меню", payload="main_menu"))
    await event.message.answer(
        text=about_text,
        parse_mode=ParseMode.HTML,
        attachments=[builder.as_markup()]
    )

@dp.message_callback(F.callback.payload == "menu_news")
async def show_news(event: MessageCallback):
    await event.answer()
    builder = InlineKeyboardBuilder()
    builder.row(CallbackButton(text="🏠 Главное меню", payload="main_menu"))
    await event.message.answer(
        text=news_text,
        parse_mode=ParseMode.HTML,
        attachments=[builder.as_markup()]
    )

@dp.message_callback(F.callback.payload == "menu_reviews")
async def show_reviews(event: MessageCallback):
    await event.answer()
    builder = InlineKeyboardBuilder()
    builder.row(CallbackButton(text="🏠 Главное меню", payload="main_menu"))
    await event.message.answer(
        text=reviews_text,
        parse_mode=ParseMode.HTML,
        attachments=[builder.as_markup()]
    )

@dp.message_callback(F.callback.payload == "menu_contacts")
async def show_contacts(event: MessageCallback):
    await event.answer()
    builder = InlineKeyboardBuilder()
    builder.row(LinkButton(text="💬 Написать в MAX", url=MAX_LINK))
    builder.row(CallbackButton(text="🏠 Главное меню", payload="main_menu"))
    await event.message.answer(
        text=(
            "📞 <b>Контакты и запись</b>\n\n"
            "📱 Телефон: " + PHONE + " (звонок или Max)\n"
            "🌐 Сайт: " + SITE + "\n\n"
            "📍 <b>Наши адреса:</b>\n"
            "• ул. Бутина, 28 (6 этаж, 49 каб.)\n"
            "• ул. Красной звезды, 51а (2 этаж, 226 каб.)\n\n"
            "Ждём вас и ваших детей! 💚"
        ),
        parse_mode=ParseMode.HTML,
        attachments=[builder.as_markup()]
    )

# ========== ЗАПУСК ЧЕРЕЗ WEBHOOK (FastAPI) ==========
async def main():
    webhook = FastAPIMaxWebhook(dp=dp, bot=bot)
    app = FastAPI(lifespan=webhook.lifespan)
    webhook.setup(app, path="/webhook")

    @app.get("/")
    async def health_check():
        return {"status": "ok"}

    @app.get("/ping")
    async def ping():
        return "OK"

    config = uvicorn.Config(app, host="0.0.0.0", port=int(os.environ.get("PORT", 8080)))
    server = uvicorn.Server(config)
    await server.serve()

if __name__ == "__main__":
    asyncio.run(main())
