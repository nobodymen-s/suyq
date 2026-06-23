import random
from datetime import datetime, timedelta
from telegram import Update, ReplyKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, ContextTypes, filters

TOKEN = "8689626782:AAFgIN3oukI-zyEmhVwfYcdqolcYIyaDOCo"
ADMIN_IDS = [1174811709, 7820346002]

cart = {}
state = {}
temp_product = {}
address = {}
comment = {}
delivery_date = {}
users = {}
stats = {"orders": 0, "revenue": 0}

days_ru = ["Понедельник","Вторник","Среда","Четверг","Пятница","Суббота","Воскресенье"]

catalog = {
    "🧼 Жидкое мыло": [
        ("Жидкое крем-мыло «Алоэ-Мята» 4,7 л", 1450),
        ("Жидкое крем-мыло «Алоэ-Мята» 1 л", 550),
        ("Жидкое крем-мыло «Белая Магнолия» 4,7 л", 1450),
        ("Жидкое крем-мыло «Белая Магнолия» 1 л", 550),
        ("Жидкое крем-мыло «Морской Бриз» 4,7 л", 1450),
        ("Жидкое крем-мыло «Морской Бриз» 1 л", 550),
        ("Жидкое крем-мыло «Жайка» 4,7 л", 900),
        ("Жидкое мыло «Вишня» 4,7 л", 1250),
        ("Жидкое мыло «Апельсин» 4,7 л", 1250),
        ("Жидкое мыло «Яблоко» 4,7 л", 1250),
        ("Хоз мыло «Ярко» 4,7 л", 1450),
        ("Хоз мыло «Ярко» 1 л", 550),
        ("Проф жидкое крем-мыло «Ярко» 5 л", 1950),
        ("Жидкое мыло «Кокос» 4,7 л", 1450),
        ("Жидкое мыло «Для бетона» 4,7 л", 900),
    ],

    "🧴 Средства для посуды": [
        ("Средство «Премиум Лимон» 4,7 л", 1500),
        ("Средство «Премиум Лимон» 1 л", 550),
        ("Средство «Премиум Яблоко» 4,7 л", 1500),
        ("Средство «Премиум Яблоко» 1 л", 550),
        ("Средство «Жайка» 4,7 л", 950),
        ("Средство «Тётя Гуля» 4,7 л", 2500),
        ("Средство «Тётя Гуля» 1 л", 700),
        ("Средство «Муравей» 1 л", 650),
        ("Средство «Муравей» 5 л", 3000),
        ("Средство «Муравей» 4,7 л", 2400),
        ("Средство в белой упк «Муравей» 1 л", 800),
    ],

    "🧺 Стирка и кондиционеры": [
        ("Жидкий порошок «Ярко» 4,7 л", 2600),
        ("Жидкий порошок «Ярко» 5 л", 2350),
        ("Жидкий порошок «Ярко» 3 л", 2950),
        ("Жидкий порошок «Ярко» 2 л", 1450),
        ("Жидкий порошок «Ярко» 1 л", 800),
        ("Кондиционер «Ярко» 4,7 л", 2600),
        ("Кондиционер «Ярко» 0,75 л", 850),
        ("Кондиционер «Ярко» 2 л", 1800),
        ("Кондиционер «Голубой» 4,7 л", 2600),
        ("Кондиционер «Голубой» 0,75 л", 850),
        ("Кондиционер «Розовый» 0,75 л", 850),
        ("Кондиционер «Розовый» 4,7 л", 2600),
        ("Жидкий порошок «Для цветного и белого» 4,7 л", 2600),
    ],

    "🧽 Чистящие средства": [
        ("Жироудалитель «Зверь» 5 л", 3100),
        ("Жироудалитель «Зверь» 0,75 л", 1000),
        ("Средство для труб «Уникрот» 1 л", 900),
        ("Средство для труб «Уникрот» 5 л", 1950),
        ("Средство для труб «Уникрот» 0,9 л", 550),
        ("Стеклоочиститель «Ярко» 4,7 л", 1400),
        ("Стеклоочиститель «Ярко» 0,5 л", 450),
    ],

    "🏠 Универсальные средства": [
        ("Средство для полов и стен 10 л", 4250),
        ("Средство для полов и стен 5 л", 2200),
        ("Средство для полов и стен 0,9 л", 750),
        ("Универсальное средство «Утя» 0,75 л", 850),
        ("Универсальное средство «Утя» 1 л", 850),
        ("Универсальное средство «Утя» 5 л", 3500),
    ],

    "🧴 Личная гигиена": [
        ("Гель для душа «Zhibek Denesy» 5 л", 2500),
        ("Гель для душа «Zhibek Denesy» 1 л", 600),
        ("Шампунь «Teniz Dauyly» 5 л", 2500),
        ("Шампунь «Teniz Dauyly» 1 л", 600),
    ],

    "🧊 Лёд и Вода": [
        ("Лёд стакан", 270),
        ("Лёд пакет", 280),
        ("Вода Кристалл 5 л", 370),
        ("Вода Кристалл 10 л", 670),
        ("Вода Кристалл 19 л", 1200),
    ],
}

def main_menu(uid):
    kb = [["🛒 Магазин", "🧺 Корзина"]]
    if uid in ADMIN_IDS:
        kb.append(["⚙️ Админка"])
    return ReplyKeyboardMarkup(kb, resize_keyboard=True)

def back():
    return ReplyKeyboardMarkup([["⬅ Назад"]], resize_keyboard=True)

def cart_kb():
    return ReplyKeyboardMarkup(
        [["➕", "➖", "❌ Удалить"],
         ["🗑 Очистить корзину"],
         ["🧺 Корзина", "⬅ Назад"]],
        resize_keyboard=True
    )

def get_dates():
    kb = []
    today = datetime.now()
    for i in range(1, 8):
        d = today + timedelta(days=i)
        if d.weekday() >= 5:
            continue
        text = f"{d.strftime('%d | %m | %y')} {days_ru[d.weekday()]}"
        kb.append([text])
    return ReplyKeyboardMarkup(kb, resize_keyboard=True)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.message.from_user.id
    users[uid] = True
    await update.message.reply_text("Меню 👇", reply_markup=main_menu(uid))

async def text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.message.from_user.id
    msg = update.message.text
    users[uid] = True

    if msg == "⬅ Назад":
        state[uid] = None
        context.user_data.clear()
        await update.message.reply_text("Меню", reply_markup=main_menu(uid))
        return

    if msg == "🛒 Магазин":
        kb = [[c] for c in catalog] + [["⬅ Назад"]]
        await update.message.reply_text("Категории:", reply_markup=ReplyKeyboardMarkup(kb, resize_keyboard=True))
        return

    if msg in catalog:
        context.user_data["cat"] = msg
        kb = [[n] for n, _ in catalog[msg]] + [["⬅ Назад"]]
        await update.message.reply_text("Товары:", reply_markup=ReplyKeyboardMarkup(kb, resize_keyboard=True))
        return

    cat = context.user_data.get("cat")
    if cat:
        for name, price in catalog[cat]:
            if msg == name:
                temp_product[uid] = (name, price)
                state[uid] = "qty"
                await update.message.reply_text(f"{name}\nЦена: {price}₸\nВведи количество:", reply_markup=back())
                return

    if state.get(uid) == "qty":
        if not msg.isdigit():
            await update.message.reply_text("Введи число")
            return
        qty = int(msg)
        name, price = temp_product[uid]
        cart.setdefault(uid, {})
        cart[uid][name] = [price, qty]
        state[uid] = None
        await update.message.reply_text(f"{name} x{qty}\n💰 {price*qty}₸", reply_markup=cart_kb())
        return

    if msg in ["➕","➖","❌ Удалить"]:
        user_cart = cart.get(uid, {})
        if not user_cart:
            return

        name = list(user_cart.keys())[-1]
        price, qty = user_cart[name]

        if msg == "➕":
            qty += 1
        elif msg == "➖" and qty > 1:
            qty -= 1
        elif msg == "❌ Удалить":
            del user_cart[name]
            await update.message.reply_text("Удалено", reply_markup=main_menu(uid))
            return

        user_cart[name] = [price, qty]
        await update.message.reply_text(f"{name} (x{qty})\n💰 {price*qty}₸")
        return

    if msg == "🗑 Очистить корзину":
        cart[uid] = {}
        await update.message.reply_text("Корзина очищена", reply_markup=main_menu(uid))
        return

    if msg == "🧺 Корзина":
        user_cart = cart.get(uid, {})
        if not user_cart:
            await update.message.reply_text("Пусто", reply_markup=main_menu(uid))
            return

        text_out = "🧺 Корзина:\n\n"
        total = 0
        for name, (price, qty) in user_cart.items():
            text_out += f"{name} — {qty} шт\n"
            total += price * qty

        text_out += f"\n💰 {total}₸\n\nНапиши: Оформить"
        await update.message.reply_text(text_out, reply_markup=cart_kb())
        return

    if msg.lower() == "оформить":
        state[uid] = "date"
        await update.message.reply_text("Выбери дату доставки:", reply_markup=get_dates())
        return

    if state.get(uid) == "date":
        delivery_date[uid] = msg
        state[uid] = "address"
        await update.message.reply_text("📍 Адрес:", reply_markup=back())
        return

    if state.get(uid) == "address":
        address[uid] = msg
        state[uid] = "comment"
        await update.message.reply_text("📝 Комментарий:")
        return

    if state.get(uid) == "comment":
        comment[uid] = msg
        user_cart = cart.get(uid, {})
        total = sum(p*q for p, q in user_cart.values())

        text_order = f"Заявка на {delivery_date[uid].split()[-1]}\n"
        text_order += f"@{update.message.from_user.username}\n\n"
        text_order += f"Адрес: {address[uid]}\n\n"
        text_order += f"Комментарий: {comment[uid]}\n\n"

        for name, (price, qty) in user_cart.items():
            text_order += f"{name} — {qty} шт × {price}₸\n"

        text_order += f"\nИТОГО: {total}₸"

        for admin in ADMIN_IDS:
            await context.bot.send_message(admin, text_order)

        stats["orders"] += 1
        stats["revenue"] += total

        cart[uid] = {}
        state[uid] = None

        await update.message.reply_text("✅ Заказ отправлен!", reply_markup=main_menu(uid))
        return

    if msg == "⚙️ Админка" and uid in ADMIN_IDS:
        kb = [["👥 Пользователи","📊 Стата"],["📢 Рассылка"],["⬅ Назад"]]
        await update.message.reply_text("Админ панель", reply_markup=ReplyKeyboardMarkup(kb, resize_keyboard=True))
        return

    if msg == "👥 Пользователи" and uid in ADMIN_IDS:
        await update.message.reply_text(f"Всего: {len(users)}")
        return

    if msg == "📊 Стата" and uid in ADMIN_IDS:
        await update.message.reply_text(f"Заказы: {stats['orders']}\nДоход: {stats['revenue']}₸")
        return

    if msg == "📢 Рассылка" and uid in ADMIN_IDS:
        state[uid] = "broadcast"
        await update.message.reply_text("Введи текст:", reply_markup=back())
        return

    if state.get(uid) == "broadcast":
        for u in users:
            try:
                await context.bot.send_message(u, msg)
            except:
                pass

        state[uid] = None
        await update.message.reply_text("Отправлено", reply_markup=main_menu(uid))
        return

def main():
    app = ApplicationBuilder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT, text))
    print("BOT RUNNING 🚀")
    app.run_polling()

if __name__ == "__main__":
    main()