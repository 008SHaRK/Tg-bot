from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes, MessageHandler, filters
import random
import re
import datetime
import requests
import asyncio

# Sadə xal sistemi
scores = {}
active_quiz = {}

# Quiz sualları
quiz_suallari = [
    {"sual": "Azərbaycanın paytaxtı haradır?", "cavab": "Bakı"},
    {"sual": "2 + 2 neçə edir?", "cavab": "4"},
    {"sual": "Dünyanın ən uzun çayı hansıdır?", "cavab": "Nil"},
]

# Fal kateqoriyaları və mesajları
fal_mesajlari = {
    "sevgi": [
        "❤️ Sevgi falın: Yaxın zamanda gözlənilməz bir görüş olacaq! 🌹",
        "💖 Romantika qoxusu var! Hisslərini ifadə etməkdən çəkinmə! ✨",
        "💕 Yeni tanışlıqlar qapıda! Ürəyini aç! 🌷"
    ],
    "pul": [
        "💰 Pul falın: Gözlənilməz gəlir əldə edəcəksən! 💵",
        "🪙 Maddi vəziyyətin yaxın günlərdə yaxşılaşacaq! 📈",
        "💎 Pul enerjin yüksəlir, qəfil qazanc ola bilər! 💸"
    ],
    "uğur": [
        "🌟 Uğur falın: Qarşında böyük fürsətlər var! 🚀",
        "🏆 Səbrin və əzmin səni mükafatlandıracaq! 💪",
        "🎯 Məqsədinə yaxınsan, dayanma! 🔥"
    ]
}

# Pulsuz AI funksiyası (Hugging Face demo endpoint)
DEMO_AI_URL = "https://api-inference.huggingface.co/models/distilgpt2"

def ask_ai(question):
    payload = {"inputs": question}
    try:
        response = requests.post(DEMO_AI_URL, json=payload, timeout=30)
        if response.status_code == 200:
            data = response.json()
            if isinstance(data, list) and "generated_text" in data[0]:
                return data[0]["generated_text"]
            return "🤖 AI cavabı hazırda mövcud deyil 😔"
        else:
            return "🤖 AI cavabı hazırda mövcud deyil 😔"
    except:
        return "🤖 AI cavabı hazırda mövcud deyil 😔"

# /start komandası
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        await update.message.reply_text(
            "Salam! Mən sənin əyləncə botunum 😎\n\n"
            "/roll – zar at\n"
            "/quiz – mini quiz\n"
            "/score – xalını gör\n"
            "/leaderboard – ən yaxşı oyunçular\n"
            "/fal – fal gör (sevgi, pul, uğur)\n"
            "/play – mahnı linki al\n"
            "/meme – random meme gör\n"
            "/zarafat – zarafatlı mesaj al\n"
            "/weather <şəhər> – hava proqnozu al\n"
            "/update – yeniliklər barədə qrupa mesaj at\n"
            "/ask – AI ilə söhbət et"
        )
    except:
        pass

# /roll komandası
async def roll(update: Update, context: ContextTypes.DEFAULT_TYPE):
    zar = random.randint(1, 6)
    user = update.message.from_user.username or update.message.from_user.first_name
    scores[user] = scores.get(user, 0) + zar
    try:
        await update.message.reply_text(f"Sənin zarın: {zar} 🎲\nXalın: {scores[user]}")
    except:
        pass

# /quiz komandası
async def quiz(update: Update, context: ContextTypes.DEFAULT_TYPE):
    question = random.choice(quiz_suallari)
    user = update.message.from_user.username or update.message.from_user.first_name
    active_quiz[user] = question
    try:
        await update.message.reply_text(f"Quiz sualı: {question['sual']}\n10 saniyə içində cavab ver!")
    except:
        pass

# /score komandası
async def score(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.message.from_user.username or update.message.from_user.first_name
    try:
        await update.message.reply_text(f"Sənin xalin: {scores.get(user,0)}")
    except:
        pass

# /leaderboard komandası
async def leaderboard(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not scores:
        try:
            await update.message.reply_text("Hələ heç kim xal toplamayıb 😅")
        except:
            pass
        return
    sorted_scores = sorted(scores.items(), key=lambda x: x[1], reverse=True)
    leaderboard_text = "🏆 Leaderboard 🏆\n\n"
    for i, (user, score) in enumerate(sorted_scores[:10], 1):
        leaderboard_text += f"{i}. {user}: {score} xal\n"
    try:
        await update.message.reply_text(leaderboard_text)
    except:
        pass

# /fal komandası
async def fal(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        try:
            await update.message.reply_text(
                "⚠️ Zəhmət olmasa kateqoriya seçin: sevgi, pul, uğur.\nMəsələn: `/fal sevgi`",
                parse_mode="Markdown"
            )
        except:
            pass
        return
    kateqoriya = context.args[0].lower()
    if kateqoriya not in fal_mesajlari:
        try:
            await update.message.reply_text("❌ Belə bir kateqoriya yoxdur. Mövcud kateqoriyalar: sevgi, pul, uğur.")
        except:
            pass
        return
    mesaj = random.choice(fal_mesajlari[kateqoriya])
    try:
        await update.message.reply_text(mesaj)
    except:
        pass

# /play komandası
async def play(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.message.from_user.username or update.message.from_user.first_name
    if context.args:
        mahnı_adı = " ".join(context.args)
        link = f"https://www.youtube.com/results?search_query={mahnı_adı.replace(' ', '+')}"
        try:
            await update.message.reply_text(f"🎵 {user}, '{mahnı_adı}' üçün link:\n{link}\nDinləyərkən əylən! 😎")
        except:
            pass
    else:
        try:
            await update.message.reply_text(f"{user}, zəhmət olmasa mahnının adını yaz: /play <mahnı adı>")
        except:
            pass

# /meme komandası
async def meme(update: Update, context: ContextTypes.DEFAULT_TYPE):
    memes = [
        "https://i.imgflip.com/1bij.jpg",
        "https://i.imgflip.com/26am.jpg",
        "https://i.imgflip.com/3si4.jpg",
        "https://i.imgflip.com/1otk96.jpg",
        "https://i.imgflip.com/4t0m5.jpg",
        "https://i.imgflip.com/2fm6x.jpg",
        "https://i.imgflip.com/1ur9b0.jpg",
        "https://i.imgflip.com/30b1gx.jpg",
        "https://i.imgflip.com/2wifvo.jpg",
        "https://i.imgflip.com/4t0o1.jpg"
    ]
    try:
        await update.message.reply_photo(photo=random.choice(memes))
    except:
        pass

# /zarafat komandası
async def zarafat(update: Update, context: ContextTypes.DEFAULT_TYPE):
    zarafatlar = [
        "😂 Zarafat vaxtıdır! Gülmək serbestdir!",
        "🤣 Bir az zarafat, bir az əyləncə!",
        "😏 Bugün səsiz olanlar zarafat etməlidir!"
    ]
    try:
        await update.message.reply_text(random.choice(zarafatlar))
    except:
        pass

# /weather komandası
async def weather(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        try:
            await update.message.reply_text("⚠️ Zəhmət olmasa şəhər adı yazın. Məsələn: /weather Baku")
        except:
            pass
        return
    city = " ".join(context.args)
    try:
        url = f"https://wttr.in/{city}?format=3"
        res = requests.get(url)
        if res.status_code == 200:
            await update.message.reply_text(f"🌤 Hava proqnozu: {res.text}")
        else:
            await update.message.reply_text("❌ Hava məlumatı alınmadı.")
    except Exception as e:
        try:
            await update.message.reply_text(f"❌ Xəta: {e}")
        except:
            pass

# /update komandası
async def update_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    GROUP_ID = -1001787290903
    try:
        await context.bot.send_message(
            chat_id=GROUP_ID,
            text="📢 Yeniliklərim var! Gəl baxmaq üçün /start yaz. 😎"
        )
        await update.message.reply_text("✅ Yenilik mesajı qrupa göndərildi.")
    except:
        pass

# /ask komandası (AI funksiyası)
async def ask(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text("⚠️ Zəhmət olmasa sualını yaz: /ask <sual>")
        return
    question = " ".join(context.args)
    await update.message.reply_text("🤖 AI cavabı hazırlanır…")
    answer = ask_ai(question)
    await update.message.reply_text(f"🤖 AI cavabı:\n{answer}")

# Gələn mesajları yoxlayan handler
async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.message.from_user.username or update.message.from_user.first_name
    text = update.message.text
    if re.search(r"https?://", text):
        try:
            await update.message.delete()
            await update.message.reply_text(f"{user}, reklam qadağandır! ❌")
        except:
            pass
        return
    if user in active_quiz:
        question = active_quiz[user]
        try:
            if text.strip().lower() == question['cavab'].lower():
                scores[user] = scores.get(user, 0) + 10
                await update.message.reply_text(f"Təbriklər! Düzgün cavab ✅\nXalın: {scores[user]}")
            else:
                await update.message.reply_text(f"Yanlış cavab ❌\nDüzgün cavab: {question['cavab']}")
            del active_quiz[user]
        except:
            pass

# Startup və gündəlik mesaj funksiyaları
async def startup_task(context: ContextTypes.DEFAULT_TYPE):
    GROUP_ID = -1001787290903
    try:
        await context.bot.send_message(
            chat_id=GROUP_ID,
            text="🔵 LostAi aktivdir! Maraqlı vaxt, oyun, fal baxdırmaq istəyirsinizsə gəlin — mən burdayam! 😎"
        )
    except:
        pass

async def daily_goodbye(context: ContextTypes.DEFAULT_TYPE):
    GROUP_ID = -1001787290903
    try:
        await context.bot.send_message(
            chat_id=GROUP_ID,
            text="👋 Hələlik dostlar, sabah görüşərik! 🌟"
        )
    except:
        pass

# Bot tokeni və qurulması
TOKEN = "8374641120:AAHwVXzvAoE8KyD8RHfXYYsszZt7Gj_qMeA"  # burada öz bot tokenini qoy
app = ApplicationBuilder().token(TOKEN).build()

# Handlers əlavə et
app.add_handler(CommandHandler("start", start))
app.add_handler(CommandHandler("roll", roll))
app.add_handler(CommandHandler("quiz", quiz))
app.add_handler(CommandHandler("score", score))
app.add_handler(CommandHandler("leaderboard", leaderboard))
app.add_handler(CommandHandler("fal", fal))
app.add_handler(CommandHandler("play", play))
app.add_handler(CommandHandler("meme", meme))
app.add_handler(CommandHandler("zarafat", zarafat))
app.add_handler(CommandHandler("weather", weather))
app.add_handler(CommandHandler("update", update_command))
app.add_handler(CommandHandler("ask", ask))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

# JobQueue istifadə edərək startup və gündəlik mesaj
job_queue = app.job_queue
job_queue.run_once(startup_task, when=0)

# Gündəlik saat 15:59 üçün interval hesabla
now = datetime.datetime.now()
target = now.replace(hour=15, minute=59, second=0, microsecond=0)
if now > target:
    target += datetime.timedelta(days=1)
seconds_until_target = (target - now).total_seconds()
job_queue.run_repeating(daily_goodbye, interval=86400, first=seconds_until_target)

# Botu işə sal
app.run_polling()
