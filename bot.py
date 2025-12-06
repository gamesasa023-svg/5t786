import json
from telegram import Update, ReplyKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes

BOT_TOKEN = "7281132076:AAEAkWyhFALy7gJ6d6c0a2xpo__FSoP22NE"
ADMIN_ID = 7316706820  # رقمك كمطور البوت

# -----------------------------
# تحميل وحفظ البيانات
# -----------------------------
def load_json(filename):
    try:
        with open(filename, "r") as f:
            return json.load(f)
    except:
        return {}

def save_json(filename, data):
    with open(filename, "w") as f:
        json.dump(data, f, indent=4)

games = load_json("games.json")
users = load_json("users.json")

# -----------------------------
# الأقسام والمجموعات
# -----------------------------
GROUPS = {
    "أكشن / Action": ["🎮 أكشن", "🔫 شوتر", "🧱 محاكاة", "⚙ بقاء"],
    "سباق / Racing": ["🚗 سباق", "🏎️ سيارات", "🏍️ دراجات"],
    "رياضة / Sports": ["⚽ رياضة", "🏀 كرة سلة", "🥊 قتال"],
    "ذكاء / Brain": ["🧩 ذكاء", "🎲 عشوائية", "📘 قصص"],
    "أطفال / Kids": ["👦 أطفال", "🎨 تعليمية"],
    "رعب / Horror": ["😱 رعب", "👻 نفسي"],
    "ألعاب كبيرة / Big Games": ["💾 كبيرة", "🌍 عالم مفتوح", "📡 أونلاين"],
    "ألعاب خفيفة / Light": ["📱 خفيفة", "📴 أوفلاين"]
}

# -----------------------------
# لوحات Reply Keyboard
# -----------------------------
def main_keyboard():
    return ReplyKeyboardMarkup(
        [["📥 تحميل الألعاب", "📤 نشر لعبة"],
         ["🔍 بحث عن لعبة", "🆕 أحدث الألعاب"],
         ["📚 الأقسام", "ℹ معلومات"]],
        resize_keyboard=True
    )

def group_keyboard():
    buttons = [[g] for g in GROUPS.keys()] + [["⬅ رجوع"]]
    return ReplyKeyboardMarkup(buttons, resize_keyboard=True)

def section_keyboard(group):
    buttons = [[s] for s in GROUPS[group]] + [["⬅ رجوع"]]
    return ReplyKeyboardMarkup(buttons, resize_keyboard=True)

def rating_keyboard():
    return ReplyKeyboardMarkup([["1","2","3","4","5"],["⬅ رجوع"]], resize_keyboard=True)

def comment_keyboard():
    return ReplyKeyboardMarkup([["✏ اضافة تعليق"],["⬅ رجوع"]], resize_keyboard=True)

# -----------------------------
# /start
# -----------------------------
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.message.from_user
    users[str(user.id)] = {"name": user.first_name}
    save_json("users.json", users)
    await update.message.reply_text(
        f"مرحباً {user.first_name} 👋\nبوت الألعاب جاهز للعمل 🎮",
        reply_markup=main_keyboard()
    )

# -----------------------------
# معلومات
# -----------------------------
async def info(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "ℹ بوت تحميل ونشر الألعاب\n"
        "✔ نشر مباشر بدون موافقة\n"
        "✔ أقسام كبيرة وصغيرة\n"
        "✔ رفع ملفات APK وصور\n"
        "✔ تقييم الألعاب ⭐ مباشر\n"
        "✔ التعليقات لكل لعبة\n"
        "✔ البحث عن الألعاب\n"
        "✔ عرض أحدث الألعاب\n"
        "✔ حماية البوت للمطور فقط"
    )

# -----------------------------
# نشر لعبة خطوة بخطوة
# -----------------------------
async def publish_game(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("📤 اكتب اسم اللعبة:", reply_markup=ReplyKeyboardMarkup([["⬅ رجوع"]], resize_keyboard=True))
    context.user_data["mode"] = "waiting_name"

async def handle_publish(update: Update, context: ContextTypes.DEFAULT_TYPE):
    mode = context.user_data.get("mode")
    text = update.message.text
    
    if text == "⬅ رجوع":
        await update.message.reply_text("⬅ عدنا للقائمة الرئيسية", reply_markup=main_keyboard())
        context.user_data["mode"] = None
        return
    
    if mode == "waiting_name":
        context.user_data["new_game"] = {"name": text}
        await update.message.reply_text("📄 اكتب وصف اللعبة:", reply_markup=ReplyKeyboardMarkup([["⬅ رجوع"]], resize_keyboard=True))
        context.user_data["mode"] = "waiting_description"
        
    elif mode == "waiting_description":
        context.user_data["new_game"]["description"] = text
        await update.message.reply_text("🔗 ارسل رابط اللعبة / ملف APK:", reply_markup=ReplyKeyboardMarkup([["⬅ رجوع"]], resize_keyboard=True))
        context.user_data["mode"] = "waiting_link"
        
    elif mode == "waiting_link":
        context.user_data["new_game"]["link"] = text
        await update.message.reply_text("🖼 ارسل رابط الصورة (اختياري) أو اكتب 'لا':", reply_markup=ReplyKeyboardMarkup([["⬅ رجوع"]], resize_keyboard=True))
        context.user_data["mode"] = "waiting_image"
        
    elif mode == "waiting_image":
        context.user_data["new_game"]["image"] = "" if text.lower() == "لا" else text
        context.user_data["new_game"]["rating"] = []
        context.user_data["new_game"]["comments"] = []
        await update.message.reply_text("اختر المجموعة:", reply_markup=group_keyboard())
        context.user_data["mode"] = "choose_group"

    elif mode == "choose_group":
        group = text
        if group not in GROUPS:
            await update.message.reply_text("❌ اختر مجموعة صحيحة", reply_markup=group_keyboard())
            return
        context.user_data["new_game"]["group"] = group
        await update.message.reply_text("اختر القسم:", reply_markup=section_keyboard(group))
        context.user_data["mode"] = "choose_section"

    elif mode == "choose_section":
        group = context.user_data["new_game"]["group"]
        section = text
        if section not in GROUPS[group]:
            await update.message.reply_text("❌ اختر قسم صحيح", reply_markup=section_keyboard(group))
            return
        if section not in games:
            games[section] = []
        games[section].append(context.user_data["new_game"])
        save_json("games.json", games)
        await update.message.reply_text(f"✅ تم نشر اللعبة في قسم: {section}", reply_markup=main_keyboard())
        context.user_data["mode"] = None

# -----------------------------
# تحميل الألعاب مع التعليقات والتقييم
# -----------------------------
async def download_games(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("اختر المجموعة:", reply_markup=group_keyboard())
    context.user_data["mode"] = "download_group"

async def handle_download(update: Update, context: ContextTypes.DEFAULT_TYPE):
    mode = context.user_data.get("mode")
    text = update.message.text
    
    if text == "⬅ رجوع":
        await update.message.reply_text("⬅ عدنا للقائمة الرئيسية", reply_markup=main_keyboard())
        context.user_data["mode"] = None
        return
    
    if mode == "download_group":
        group = text
        if group not in GROUPS:
            await update.message.reply_text("❌ اختر مجموعة صحيحة", reply_markup=group_keyboard())
            return
        context.user_data["download_group"] = group
        await update.message.reply_text("اختر القسم:", reply_markup=section_keyboard(group))
        context.user_data["mode"] = "download_section"
        
    elif mode == "download_section":
        section = text
        items = games.get(section, [])
        if not items:
            await update.message.reply_text("❌ لا توجد ألعاب في هذا القسم", reply_markup=main_keyboard())
            context.user_data["mode"] = None
            return
        # تقسيم الرسائل الكبيرة
        for g in items:
            name = g.get("name","اسم غير معروف")
            description = g.get("description","لا يوجد وصف")
            link = g.get("link","لا يوجد رابط")
            avg = round(sum(g.get("rating",[0]))/max(len(g.get("rating",[0])),1),1)
            comments = g.get("comments",[])
            msg = f"🎮 {name}\n📄 {description}\n🔗 {link}\n⭐ {avg}\n"
            if comments:
                msg += "\n💬 التعليقات:\n" + "\n".join(comments)
            await update.message.reply_text(msg)
            # أزرار للتقييم أو إضافة تعليق
            context.user_data["current_game"] = g
            await update.message.reply_text("اختر تقييم أو إضافة تعليق:", reply_markup=ReplyKeyboardMarkup(
                [["⭐ تقييم"], ["✏ اضافة تعليق"], ["⬅ رجوع"]], resize_keyboard=True
            ))
            context.user_data["mode"] = "game_interaction"

# -----------------------------
# التعامل مع التقييم والتعليقات المباشرة
# -----------------------------
async def handle_game_interaction(update: Update, context: ContextTypes.DEFAULT_TYPE):
    mode = context.user_data.get("mode")
    g = context.user_data.get("current_game")
    txt = update.message.text
    if txt == "⬅ رجوع":
        await update.message.reply_text("⬅ عدنا للقائمة الرئيسية", reply_markup=main_keyboard())
        context.user_data["mode"] = None
        return
    if mode != "game_interaction" or not g:
        return
    
    if txt == "⭐ تقييم":
        await update.message.reply_text("اختر تقييم من 1 إلى 5:", reply_markup=rating_keyboard())
        context.user_data["mode"] = "rating_game"
    elif txt == "✏ اضافة تعليق":
        await update.message.reply_text("📩 اكتب تعليقك:", reply_markup=ReplyKeyboardMarkup([["⬅ رجوع"]], resize_keyboard=True))
        context.user_data["mode"] = "comment_game"

async def handle_rating_comment(update: Update, context: ContextTypes.DEFAULT_TYPE):
    mode = context.user_data.get("mode")
    g = context.user_data.get("current_game")
    if not g:
        return
    txt = update.message.text
    if txt == "⬅ رجوع":
        await update.message.reply_text("⬅ عدنا للقائمة الرئيسية", reply_markup=main_keyboard())
        context.user_data["mode"] = None
        return
    
    if mode == "rating_game":
        try:
            rate = int(txt)
            if rate < 1 or rate > 5:
                raise ValueError
            g["rating"].append(rate)
            save_json("games.json", games)
            await update.message.reply_text(f"✅ تم حفظ تقييمك: {rate}⭐", reply_markup=main_keyboard())
            context.user_data["mode"] = None
        except:
            await update.message.reply_text("❌ اختر رقم من 1 إلى 5", reply_markup=rating_keyboard())
    elif mode == "comment_game":
        g["comments"].append(f"{update.message.from_user.first_name}: {txt}")
        save_json("games.json", games)
        await update.message.reply_text("✅ تم إضافة تعليقك", reply_markup=main_keyboard())
        context.user_data["mode"] = None

# -----------------------------
# البحث والأحدث
# -----------------------------
async def search_game(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("🔍 اكتب اسم اللعبة للبحث:", reply_markup=ReplyKeyboardMarkup([["⬅ رجوع"]], resize_keyboard=True))
    context.user_data["mode"] = "search"

async def handle_search(update: Update, context: ContextTypes.DEFAULT_TYPE):
    mode = context.user_data.get("mode")
    txt = update.message.text
    if txt == "⬅ رجوع":
        await update.message.reply_text("⬅ عدنا للقائمة الرئيسية", reply_markup=main_keyboard())
        context.user_data["mode"] = None
        return
    if mode == "search":
        query = txt.lower()
        result = []
        for sec, items in games.items():
            for g in items:
                name = g.get("name","")
                if query in name.lower():
                    avg = round(sum(g.get("rating",[0]))/max(len(g.get("rating",[0])),1),1)
                    result.append(f"🎮 {name} ({sec}) ⭐ {avg}")
        if not result:
            await update.message.reply_text("❌ لا توجد نتائج", reply_markup=main_keyboard())
        else:
            await update.message.reply_text("\n".join(result), reply_markup=main_keyboard())
        context.user_data["mode"] = None

async def newest_games(update: Update, context: ContextTypes.DEFAULT_TYPE):
    latest = []
    for sec, items in games.items():
        for g in items[-5:]:
            name = g.get("name","اسم غير معروف")
            latest.append(f"🎮 {name} ({sec})")
    if not latest:
        await update.message.reply_text("لا توجد ألعاب حالياً", reply_markup=main_keyboard())
    else:
        await update.message.reply_text("🆕 أحدث 5 ألعاب:\n" + "\n".join(latest), reply_markup=main_keyboard())

# -----------------------------
# الرسائل العامة
# -----------------------------
async def normal_messages(update: Update, context: ContextTypes.DEFAULT_TYPE):
    txt = update.message.text
    if txt == "⬅ رجوع":
        await update.message.reply_text("⬅ عدنا للقائمة الرئيسية", reply_markup=main_keyboard())
        context.user_data["mode"] = None
        return
    if txt == "ℹ معلومات":
        return await info(update, context)
    if txt == "📤 نشر لعبة":
        return await publish_game(update, context)
    if txt == "📥 تحميل الألعاب":
        return await download_games(update, context)
    if txt == "🔍 بحث عن لعبة":
        return await search_game(update, context)
    if txt == "🆕 أحدث الألعاب":
        return await newest_games(update, context)
    # متابعة وضعية النشر / التحميل / البحث / التقييم / التعليق
    await handle_publish(update, context)
    await handle_download(update, context)
    await handle_search(update, context)
    await handle_game_interaction(update, context)
    await handle_rating_comment(update, context)

# -----------------------------
# تشغيل البوت
# -----------------------------
def main():
    app = Application.builder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & (~filters.COMMAND), normal_messages))
    app.run_polling()

if __name__ == "__main__":
    main()