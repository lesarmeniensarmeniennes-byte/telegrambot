import asyncio
from telegram import Update, InputFile
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
from bot import ArmenieInfoBot
from image_generator import ArmenieInfoImageGenerator
import io
import os

# Remplacez par votre token
TOKEN = "8869646682:AAEqcOusf04QnDrSGQSe5wKPRgjoF0mZA3U"

article_bot = ArmenieInfoBot()
image_generator = ArmenieInfoImageGenerator()

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Commande /start"""
    await update.message.reply_text(
        "🇦🇲 Bonjour ! Je suis le bot Arménie Info.\n\n"
        "Envoyez-moi un lien d'article, je le traduis en français "
        "et je crée une image pour vous !\n\n"
        "Commandes :\n"
        "/start - Ce message\n"
        "/help - Aide"
    )

async def help_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Commande /help"""
    await update.message.reply_text(
        "📌 Comment utiliser le bot :\n\n"
        "1. Copiez un lien d'article\n"
        "2. Envoyez-le ici\n"
        "3. Le bot traduit et génère une image\n\n"
        "Fonctionne avec : articles, posts Facebook, X, etc."
    )

async def handle_url(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Gère les URLs envoyées"""
    url = update.message.text.strip()
    
    if not url.startswith(('http://', 'https://')):
        await update.message.reply_text("❌ Veuillez envoyer une URL valide (commençant par http:// ou https://)")
        return
    
    msg = await update.message.reply_text("🔄 Traitement en cours...")
    
    try:
        # Extraction
        contenu = article_bot.extraire_contenu(url)
        
        # Traduction
        traduit = article_bot.traduire(contenu['contenu'], contenu['titre'])
        
        # Image
        img_fond = None
        if contenu['image_url']:
            img_fond = article_bot.telecharger_image(contenu['image_url'])
        
        image = image_generator.create_image(
            bg_img=img_fond,
            title=traduit['titre'],
            cat="Societe",
            src=contenu['source_domaine']
        )
        
        # Sauvegarder en mémoire
        img_bytes = io.BytesIO()
        image.save(img_bytes, format='JPEG', quality=92)
        img_bytes.seek(0)
        
        # Supprimer message d'attente
        try:
            await msg.delete()
        except:
            pass
        
        # Envoyer l'image
        await update.message.reply_photo(
            photo=InputFile(img_bytes, filename='armenie_info.jpg'),
            caption=f"📰 *{traduit['titre']}*\n\n🔗 {url}",
            parse_mode=None
        )
        
        # Envoyer l'article
        article = f"📝 *Article traduit*\n\n{traduit['contenu'][:3000]}\n\n🔗 Source: {url}"
        
        if len(article) > 4000:
            for i in range(0, len(article), 4000):
                await update.message.reply_text(article[i:i+4000], parse_mode=None)
        else:
            await update.message.reply_text(article, parse_mode=None)
            
    except Exception as e:
        try:
            await msg.delete()
        except:
            pass
        await update.message.reply_text(f"❌ Erreur : {str(e)}")

def main():
    """Lance le bot"""
    app = Application.builder().token(TOKEN).build()
    
    app.add_handler(CommandHandler('start', start))
    app.add_handler(CommandHandler('help', help_cmd))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_url))
    
    print("🤖 Bot Arménie Info démarré !")
    print("Appuyez sur Ctrl+C pour arrêter")
    app.run_polling()

if __name__ == '__main__':
    main()
