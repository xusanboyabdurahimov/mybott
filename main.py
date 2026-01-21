import asyncio
import logging
import sys
import random
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
from aiogram.types import BotCommand, ReplyKeyboardMarkup, KeyboardButton

# --- KONFIGURATSIYA ---
TOKEN = os.getenv("8422699263:AAFtxx6y7aemdfAnk8xHp_wy6Hyxn5C8y9A")
ADMIN_ID = 7815675176

# Xatoliklarni ko'rib turish uchun logging
logging.basicConfig(level=logging.INFO)

bot = Bot(token=TOKEN)
dp = Dispatcher()

# MA'LUMOTLARNI SAQLASH
user_data = {}
all_users = set()

# --- SAVOLLAR BAZASI ---
questions_db = {
    "HTML": [
        {"q": "HTML-da 'Hyperlink' yaratish uchun qaysi teg ishlatiladi?", "options": ["<link>", "<a>", "<href>"],
         "correct": 1},
        {"q": "Qaysi teg matnni qalin (bold) qiladi?", "options": ["<style>", "<b>", "<i>"], "correct": 1},
        {"q": "Tartiblangan ro'yxat qaysi teg bilan boshlanadi?", "options": ["<ul>", "<li>", "<ol>"], "correct": 2},
        {"q": "Rasmni sahifaga qo'shish uchun qaysi atribut majburiy?", "options": ["src", "alt", "href"],
         "correct": 0},
        {"q": "HTML5-da video qo'shish uchun qaysi teg ishlatiladi?", "options": ["<media>", "<video>", "<source>"],
         "correct": 1},
        {"q": "Formada foydalanuvchi ma'lumot kiritishi uchun qaysi teg kerak?",
         "options": ["<input>", "<label>", "<form>"], "correct": 0},
        {"q": "Sahifa sarlavhasi (tabda) qaysi teg ichida yoziladi?", "options": ["<body>", "<head>", "<title>"],
         "correct": 2},
        {"q": "HTML-da eng kichik sarlavha darajasi qaysi?", "options": ["<h1>", "<h6>", "<h3>"], "correct": 1},
        {"q": "Yangi qatorga o'tish tegi qaysi?", "options": ["<break>", "<lb>", "<br>"], "correct": 2},
        {"q": "Jadvalda qator yaratish tegi qaysi?", "options": ["<td>", "<tr>", "<th>"], "correct": 1},
        {"q": "HTML-da 'id' va 'class' farqi nimada?",
         "options": ["Farqi yo'q", "ID faqat bitta", "Class ko'p elementga"], "correct": 1},
        {"q": "Sayt ikonkasi (favicon) qayerda ko'rsatiladi?",
         "options": ["Body ichida", "Brauzer tabida", "Faqat pastda"], "correct": 1},
        {"q": "Meta charset='UTF-8' nima uchun kerak?",
         "options": ["Rang uchun", "Simvollarni to'g'ri ko'rsatish uchun", "Tezlik uchun"], "correct": 1},
        {"q": "HTML-da tugma yaratish tegi?", "options": ["<button>", "<input type='btn'>", "<press>"], "correct": 0},
        {"q": "Qaysi teg matnni kursiv (italic) qiladi?", "options": ["<em>", "<i>", "Ikkalasi ham"], "correct": 2},
        {"q": "HTML5-ning yangi semantic tegi qaysi?", "options": ["<div>", "<section>", "<span>"], "correct": 1},
        {"q": "Qaysi atribut inputni to'ldirish majburiy ekanini bildiradi?",
         "options": ["important", "required", "must"], "correct": 1},
        {"q": "Radio button nima uchun ishlatiladi?", "options": ["Birini tanlash", "Matn kiritish", "Fayl yuklash"],
         "correct": 0},
        {"q": "HTML-da eng katta sarlavha tegi?", "options": ["<hmax>", "<h1>", "<h6>"], "correct": 1},
        {"q": "Kodlarni sahifada ko'rsatish uchun qaysi teg ishlatiladi?", "options": ["<code>", "<script>", "<pre>"],
         "correct": 0},
    ],
    "CSS": [
        {"q": "CSS nima degani?",
         "options": ["Creative Style Sheets", "Cascading Style Sheets", "Computer Style Sheets"], "correct": 1},
        {"q": "Elementning ichki masofasini qaysi xususiyat boshqaradi?", "options": ["margin", "border", "padding"],
         "correct": 2},
        {"q": "ID selektori qaysi belgi bilan yoziladi?", "options": [".", "#", "*"], "correct": 1},
        {"q": "Matn rangini o'zgartirish uchun qaysi xususiyat ishlatiladi?",
         "options": ["text-color", "font-style", "color"], "correct": 2},
        {"q": "Flexbox-da asosiy o'q (main axis) bo'ylab elementlarni tekislash qaysi?",
         "options": ["align-items", "justify-content", "flex-direction"], "correct": 1},
        {"q": "Elementning tashqi masofasini qaysi xususiyat boshqaradi?", "options": ["padding", "margin", "spacing"],
         "correct": 1},
        {"q": "Z-index nima vazifani bajaradi?",
         "options": ["Element kengligi", "Qatlamlar tartibi (ustma-ust)", "Shaffoflik"], "correct": 1},
        {"q": "CSS-da rangni shaffof qilish formati qaysi?", "options": ["HEX", "RGB", "RGBA"], "correct": 2},
        {"q": "Position: sticky nima qiladi?",
         "options": ["Elementni skrol qilinganda yopishtiradi", "Elementni yashiradi", "Doim o'rtada saqlaydi"],
         "correct": 0},
        {"q": "Matnni o'rtaga keltirish xususiyati qaysi?",
         "options": ["align: center", "text-align: center", "font-center"], "correct": 1},
        {"q": "CSS grid-da qatorlar va ustunlar orasidagi masofa qaysi?", "options": ["gap", "margin", "padding"],
         "correct": 0},
        {"q": "Media query nima uchun kerak?",
         "options": ["Ranglarni o'zgartirish", "Responsive (moslashuvchan) dizayn", "Rasm yuklash"], "correct": 1},
        {"q": "Elementni butunlay yashirish (joyini ham olmaydi) usuli qaysi?",
         "options": ["visibility: hidden", "display: none", "opacity: 0"], "correct": 1},
        {"q": "Font-family xususiyati nima uchun?",
         "options": ["Shrift o'lchami", "Shrift turi (oila)", "Shrift rangi"], "correct": 1},
        {"q": "Border-radius: 50% elementni qanday shaklga keltiradi?", "options": ["Kvadrat", "Doira", "Uchburchak"],
         "correct": 1},
        {"q": "Hover pseudo-klassi qachon ishlaydi?",
         "options": ["Sichqoncha ustiga kelganda", "Tugma bosilganda", "Sahifa yuklanganda"], "correct": 0},
        {"q": "Background-repeat: no-repeat nima qiladi?",
         "options": ["Fon rasmini takrorlamaydi", "Fonni kattalashtiradi", "Fonni o'chiradi"], "correct": 0},
        {"q": "CSS-da !important nima vazifani bajaradi?",
         "options": ["Xatolikni bildiradi", "Eng yuqori ustunlik (prioritet) beradi", "Kod yozishni to'xtatadi"],
         "correct": 1},
        {"q": "vh va vw o'lchov birliklari nimaga asoslanadi?",
         "options": ["Piksellarga", "Ekran o'lchamiga (viewport)", "Shrift o'lchamiga"], "correct": 1},
        {"q": "CSS-da o'zgaruvchi (variable) qanday belgilar bilan boshlanadi?", "options": ["$", "@", "--"],
         "correct": 2},
    ],
    "JavaScript": [
        {"q": "JS-da o'zgarmas qiymat qanday e'lon qilinadi?", "options": ["let", "var", "const"], "correct": 2},
        {"q": "Brauzerda ogohlantirish oynasini chiqarish funksiyasi qaysi?",
         "options": ["alert()", "msg()", "console.log()"], "correct": 0},
        {"q": "Massivning oxiriga yangi element qo'shish metodi qaysi?", "options": ["pop()", "push()", "shift()"],
         "correct": 1},
        {"q": "Qiymat va ma'lumot turini baravar (qat'iy) tekshirish operatori qaysi?", "options": ["==", "=", "==="],
         "correct": 2},
        {"q": "Async/Await nima uchun ishlatiladi?",
         "options": ["Asinxron kodlar bilan ishlash", "Dizayn berish", "Loop yaratish"], "correct": 0},
        {"q": "JavaScript-da 'typeof []' natijasi nima bo'ladi?", "options": ["array", "object", "null"], "correct": 1},
        {"q": "Quyidagilardan qaysi biri JavaScript kutubxonasi/freymvorki?", "options": ["Django", "React", "Laravel"],
         "correct": 1},
        {"q": "Spread operator qanday yoziladi?", "options": ["...", "---", "***"], "correct": 0},
        {"q": "NaN qisqartmasining ma'nosi nima?", "options": ["Not a Number", "Now and Next", "New and Null"],
         "correct": 0},
        {"q": "Math.random() funksiyasi nima qaytaradi?",
         "options": ["0 va 1 oralig'idagi son", "1 va 10 oralig'idagi son", "Faqat butun son"], "correct": 0},
        {"q": "Massivning birinchi elementini o'chirish metodi qaysi?", "options": ["pop()", "shift()", "push()"],
         "correct": 1},
        {"q": "DOM nima?", "options": ["Document Object Model", "Data Object Mode", "Digital Output Media"],
         "correct": 0},
        {"q": "JavaScript-da qaysi turdagi 'loop' mavjud emas?", "options": ["for", "while", "foreach_inline"],
         "correct": 2},
        {"q": "Local Storage-da ma'lumot saqlash muddati qancha?",
         "options": ["1 soat", "Brauzer yopilguncha", "O'chirilmaguncha saqlanadi"], "correct": 2},
        {"q": "Map() metodi nima qaytaradi?", "options": ["Yangi massiv", "Bitta qiymat", "Hech narsa"], "correct": 0},
        {"q": "Qaysi belgi JavaScript-da 'va' (AND) operatorini bildiradi?", "options": ["||", "&&", "!"],
         "correct": 1},
        {"q": "Arrow function qanday yoziladi?", "options": ["() => {}", "function()", "callback{}"], "correct": 0},
        {"q": "O'zgaruvchini satr (string) turiga o'tkazish metodi qaysi?",
         "options": ["toString()", "toInteger()", "parse()"], "correct": 0},
        {"q": "Closure (yopiq muhit) nima?",
         "options": ["Ichki funksiyani tashqi o'zgaruvchilarni eslab qolishi", "Dasturni yopish", "CSS xususiyati"],
         "correct": 0},
        {"q": "JavaScript qaysi yilda yaratilgan?", "options": ["1995", "2005", "1991"], "correct": 0}
    ],
    "Vue.js": [
        {"q": "Vue-da ikki tomonlama bog'lash (two-way binding)?", "options": ["v-bind", "v-model", "v-on"],
         "correct": 1},
        {"q": "Vue 3-da asosiy API turlari qaysilar?", "options": ["Options API", "Composition API", "Ikkalasi ham"],
         "correct": 2},
        {"q": "Vue-da reactive o'zgaruvchi yaratish?", "options": ["ref()", "reactive()", "Ikkalasi ham"],
         "correct": 2},
        {"q": "Pinia nima?", "options": ["State management", "CSS framework", "Router"], "correct": 0},
        {"q": "Vue-da 'v-on' qisqartmasi qaysi?", "options": [":", "@", "#"], "correct": 1},
        {"q": "Vite nima?", "options": ["Build tool", "CSS framework", "Baza"], "correct": 0},
        {"q": "Vue-da komponentlararo ma'lumot uzatish (otadan bolaga)?", "options": ["props", "emit", "provide"],
         "correct": 0},
        {"q": "Bolalar komponentidan ota komponentga xabar yuborish?", "options": ["props", "emit", "inject"],
         "correct": 1},
        {"q": "Vue 3-da setup() funksiyasi qachon ishga tushadi?",
         "options": ["Komponent yaratilishidan oldin", "Mount bo'lgandan keyin", "Update bo'lganda"], "correct": 0},
        {"q": "Vue-da shartli renderlash uchun qaysi direktiva ishlatiladi?", "options": ["v-for", "v-if", "v-model"],
         "correct": 1},
        {"q": "Vue-da ro'yxatlarni (list) chiqarish uchun qaysi direktiva kerak?",
         "options": ["v-show", "v-on", "v-for"], "correct": 2},
        {"q": "Computed property va Methods farqi nimada?",
         "options": ["Computed keshlanadi", "Farqi yo'q", "Methods tezroq"], "correct": 0},
        {"q": "Vue Router-da sahifani o'zgartirish uchun qaysi teg ishlatiladi?",
         "options": ["<a>", "<router-link>", "<link>"], "correct": 1},
        {"q": "v-show va v-if farqi nimada?",
         "options": ["v-show CSS (display) orqali yashiradi", "v-if tezroq", "Farqi yo'q"], "correct": 0},
        {"q": "Vue lifecycle-da komponent DOM-ga qo'shilganda qaysi hook ishlaydi?",
         "options": ["onCreated", "onMounted", "onUpdated"], "correct": 1},
        {"q": "Vue-da 'v-bind' qisqartmasi qaysi?", "options": ["@", "#", ":"], "correct": 2},
        {"q": "Vue-da 'Slot' nima uchun kerak?",
         "options": ["Komponent ichiga kontent joylash uchun", "Rang berish uchun", "Loop uchun"], "correct": 0},
        {"q": "Vue 3-da 'Teleport' nima?",
         "options": ["Komponentni boshqa joyga ko'chirish", "Tezlikni oshirish", "Ma'lumot uzatish"], "correct": 0},
        {"q": "Vue-da 'Watchers' nima vazifani bajaradi?",
         "options": ["O'zgaruvchi o'zgarishini kuzatish", "Xatolarni topish", "Loop qilish"], "correct": 0},
        {"q": "Vue-da 'v-once' nima qiladi?",
         "options": ["Faqat bir marta render qiladi", "Sahifani yangilaydi", "Xatoni o'chiradi"], "correct": 0}
    ],
    "Nuxt.js": [
        {"q": "Nuxt.js asosi nima?", "options": ["React", "Vue.js", "Angular"], "correct": 1},
        {"q": "SSR nima?", "options": ["Server Side Rendering", "Static Site", "Client Side"], "correct": 0},
        {"q": "Nuxt-da avtomatik routing qaysi papkada?", "options": ["assets", "pages", "components"], "correct": 1},
        {"q": "Nuxt 3 TypeScript-ni qo'llab-quvvatlaydimi?", "options": ["Ha, to'liq", "Yo'q", "Pullik"], "correct": 0},
        {"q": "Nuxt-da SEO uchun head qismini boshqarish?", "options": ["useHead", "useMeta", "useSEO"], "correct": 0},
        {"q": "Nuxt 3 da server API-lar qayerda yoziladi?", "options": ["api/", "server/api/", "backend/"],
         "correct": 1},
        {"q": "Nuxt-da layoutlar qaysi papkada?", "options": ["layouts/", "styles/", "views/"], "correct": 0},
        {"q": "Nuxt-da 'middleware' nima uchun?",
         "options": ["Sahifaga kirishdan oldin tekshiruv", "Rasmlar uchun", "Baza uchun"], "correct": 0},
        {"q": "Nuxt-da komponentlar qanday yuklanadi?", "options": ["Auto-import", "Manual import", "Faqat configda"],
         "correct": 0},
        {"q": "Nuxt 3 da ma'lumotlarni fetch qilish?", "options": ["useFetch", "axios", "fetch()"], "correct": 0},
        {"q": "Nuxt static site generation (SSG) buyrug'i?", "options": ["nuxt build", "nuxt generate", "nuxt start"],
         "correct": 1},
        {"q": "Nuxt-da 'public/' papkasi nima uchun?", "options": ["Statik fayllar", "Kodlar", "Modullar"],
         "correct": 0},
        {"q": "Nuxt-da 'Nitro' nima?", "options": ["Server dvigateli", "Animatsiya", "Dizayn"], "correct": 0},
        {"q": "Nuxt 3 da global o'zgaruvchilar (composables) qayerda?", "options": ["composables/", "hooks/", "utils/"],
         "correct": 0},
        {"q": "Nuxt-da sahifa o'tish animatsiyasi tegi?",
         "options": ["<NuxtPage />", "<NuxtTransition />", "<NuxtLayout />"], "correct": 0},
        {"q": "Hydration nima?", "options": ["Clientda Vue-ning jonlanishi", "CSS yuklash", "Ma'lumot o'chirish"],
         "correct": 0},
        {"q": "Nuxt-da qaysi papka avtomatik route hosil qilmaydi?", "options": ["components/", "pages/", "server/"],
         "correct": 0},
        {"q": "Nuxt config fayli nomi?", "options": ["nuxt.config.ts", "nuxt.ts", "config.nuxt.js"], "correct": 0},
        {"q": "Nuxt-da universal rendering nima?", "options": ["SSR va CSR birgalikda", "Faqat SSR", "Faqat Static"],
         "correct": 0},
        {"q": "Nuxt-da tashqi modullar qayerga qo'shiladi?", "options": ["modules: []", "plugins: []", "imports: []"],
         "correct": 0}
    ]
}


# --- KEYBOARDS ---
def get_main_menu():
    kb = [
        [KeyboardButton(text="Testni Boshlash 🚀")],
        [KeyboardButton(text="Statistika 📊"), KeyboardButton(text="Yordam ❓")]
    ]
    return ReplyKeyboardMarkup(keyboard=kb, resize_keyboard=True)


def get_categories():
    kb = [
        [KeyboardButton(text="HTML"), KeyboardButton(text="CSS")],
        [KeyboardButton(text="JavaScript"), KeyboardButton(text="Vue.js")],
        [KeyboardButton(text="Nuxt.js")],
        [KeyboardButton(text="Ortga 🔙")]
    ]
    return ReplyKeyboardMarkup(keyboard=kb, resize_keyboard=True)


# --- LOGIKA ---

async def send_next_question(user_id: int):
    data = user_data.get(user_id)
    if not data or 'current_questions' not in data: return

    step = data['step']
    questions = data['current_questions']

    if step < len(questions):
        item = questions[step]
        await bot.send_poll(
            chat_id=user_id,
            question=f"{data['category']} | {step + 1}/{len(questions)}: {item['q']}",
            options=item['options'],
            type='quiz',
            correct_option_id=item['correct'],
            is_anonymous=False
        )
    else:
        name = data['name']
        score = data['score']
        total = len(questions)

        # Natijani foydalanuvchiga yuborish
        await bot.send_message(
            user_id,
            f"O'yin tugadi, **{name}**! 🎉\n\nBo'lim: **{data['category']}**\nNatija: **{score}** / {total}",
            reply_markup=get_main_menu()
        )

        # Natijani Admin (sizga) yuborish (ixtiyoriy, lekin foydali)
        try:
            await bot.send_message(ADMIN_ID,
                                   f"📈 Yangi natija!\nUser: {name}\nID: {user_id}\nBo'lim: {data['category']}\nNatija: {score}/{total}")
        except:
            pass  # Admin botni bloklagan bo'lsa xatolik bermaydi


@dp.message(Command("start"))
async def start_handler(message: types.Message):
    user_id = message.from_user.id
    name = message.from_user.first_name
    all_users.add(user_id)
    user_data[user_id] = {'step': 0, 'score': 0, 'name': name}
    await message.answer(f"Assalomu alaykum, **{name}**! 🚀\nFrontend Quizga xush kelibsiz!",
                         reply_markup=get_main_menu())


@dp.message(F.text == "Testni Boshlash 🚀")
async def show_cats(message: types.Message):
    await message.answer("Qaysi bo'lim bo'yicha test topshirasiz?", reply_markup=get_categories())


@dp.message(F.text.in_(questions_db.keys()))
async def start_quiz(message: types.Message):
    user_id = message.from_user.id
    category = message.text

    # Savollarni nusxalash va tasodifiy tartiblash
    shuffled = questions_db[category].copy()
    random.shuffle(shuffled)

    if user_id not in user_data:
        user_data[user_id] = {'name': message.from_user.first_name}

    user_data[user_id].update({
        'step': 0,
        'score': 0,
        'category': category,
        'current_questions': shuffled
    })

    await message.answer(f"Boshladik! Bo'lim: **{category}**", reply_markup=types.ReplyKeyboardRemove())
    await send_next_question(user_id)


@dp.poll_answer()
async def handle_answer(poll_answer: types.PollAnswer):
    user_id = poll_answer.user.id
    data = user_data.get(user_id)
    if not data or 'current_questions' not in data: return

    questions = data['current_questions']

    # Javobni tekshirish
    if poll_answer.option_ids[0] == questions[data['step']]['correct']:
        data['score'] += 1

    data['step'] += 1
    # Keyingi savoldan oldin biroz kutish (tabiiy ko'rinishi uchun)
    await asyncio.sleep(0.5)
    await send_next_question(user_id)


@dp.message(F.text == "Statistika 📊")
async def stat_handler(message: types.Message):
    count = len(all_users)
    if message.from_user.id == ADMIN_ID:
        await message.answer(f"📊 **Admin paneli**\nBotdagi jami foydalanuvchilar: {count} ta")
    else:
        await message.answer(
            f"Hurmatli **{message.from_user.first_name}**, hozirda botimizdan {count} kishi bilimini oshirish uchun foydalanmoqda! ✅")


@dp.message(F.text == "Ortga 🔙")
async def back(message: types.Message):
    await message.answer("Asosiy menyu:", reply_markup=get_main_menu())


@dp.message(F.text == "Yordam ❓")
async def help_handler(message: types.Message):
    await message.answer(
        "Ushbu bot orqali Frontend (HTML, CSS, JS, Vue, Nuxt) bo'yicha bilimingizni sinashingiz mumkin.\n\n"
        "1. 'Testni Boshlash' tugmasini bosing.\n"
        "2. Yo'nalishni tanlang.\n"
        "3. Savollarga javob bering.")


async def main():
    # Bot buyruqlarini menyuda ko'rsatish
    await bot.set_my_commands([BotCommand(command="/start", description="Botni qayta ishga tushirish")])
    print("Bot ishga tushdi...")
    await dp.start_polling(bot)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        logging.info("Bot to'xtatildi")