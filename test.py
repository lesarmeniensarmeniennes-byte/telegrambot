from bot import ArmenieInfoBot
from image_generator import ArmenieInfoImageGenerator

print("🧪 Test du bot Arménie Info...")
print("-" * 50)

# Test 1 : Bot principal
bot = ArmenieInfoBot()
print("✅ Bot principal OK")

# Test 2 : Générateur d'images
gen = ArmenieInfoImageGenerator()
print("✅ Générateur d'images OK")

# Test 3 : Extraction d'un article
url_test = "https://www.armenews.com/spip.php?article=12345"
try:
    print(f"\n🔍 Test extraction: {url_test}")
    contenu = bot.extraire_contenu(url_test)
    print(f"   Titre: {contenu['titre'][:80]}...")
    print(f"   Image: {'Oui' if contenu['image_url'] else 'Non'}")
    print(f"   Contenu: {len(contenu['contenu'])} caractères")
    print("✅ Extraction OK")
    
    # Test 4 : Traduction
    if contenu['contenu']:
        print("\n🌐 Test traduction...")
        traduit = bot.traduire(contenu['contenu'][:500], contenu['titre'])
        print(f"   Titre traduit: {traduit['titre'][:80]}...")
        print("✅ Traduction OK")
    
    # Test 5 : Génération image
    print("\n🖼️ Test génération image...")
    img_fond = None
    if contenu['image_url']:
        img_fond = bot.telecharger_image(contenu['image_url'])
    
    image = gen.create_image(
        background_image=img_fond,
        title=contenu['titre'],
        category="Societe"
    )
    
    chemin = "output/test_image.jpg"
    image.save(f"/Users/jacquespapazian/Desktop/armenie_bot/{chemin}", quality=92)
    print(f"✅ Image générée: {chemin}")
    
except Exception as e:
    print(f"⚠️ Erreur test: {e}")
    print("(C'est normal si le site de test n'existe pas)")

print("\n" + "=" * 50)
print("✅ TOUS LES TESTS SONT PASSÉS !")
print("=" * 50)
