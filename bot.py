import requests
from bs4 import BeautifulSoup
from deep_translator import GoogleTranslator
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import textwrap
from urllib.parse import urlparse
import io
import os

class ArmenieInfoBot:
    def __init__(self):
        self.translator = GoogleTranslator(source='auto', target='fr')
        
    def extraire_contenu(self, url):
        """Extrait le contenu d'un article depuis n'importe quelle URL"""
        try:
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }
            response = requests.get(url, headers=headers, timeout=10)
            soup = BeautifulSoup(response.content, 'html.parser')
            
            title = None
            for tag in [('meta', {'property': 'og:title'}), ('meta', {'name': 'twitter:title'}), ('h1', {})]:
                elem = soup.find(tag[0], tag[1]) if tag[1] else soup.find(tag[0])
                if elem:
                    title = elem.get('content') if tag[0] == 'meta' else elem.get_text().strip()
                    if title:
                        break
            if not title:
                title = soup.find('title').get_text().strip() if soup.find('title') else "Article sans titre"
            
            image_url = None
            for tag in [('meta', {'property': 'og:image'}), ('meta', {'name': 'twitter:image'})]:
                elem = soup.find(tag[0], tag[1])
                if elem and elem.get('content'):
                    image_url = elem.get('content')
                    break
            if not image_url:
                img = soup.find('img')
                if img and img.get('src'):
                    image_url = img.get('src')
                    if not image_url.startswith('http'):
                        from urllib.parse import urljoin
                        image_url = urljoin(url, image_url)
            
            for script in soup(["script", "style", "nav", "footer", "header"]):
                script.decompose()
            
            paragraphs = soup.find_all('p')
            content = ' '.join([p.get_text().strip() for p in paragraphs if len(p.get_text().strip()) > 20])
            
            return {
                'titre': title,
                'image_url': image_url,
                'contenu': content[:3000],
                'source_url': url,
                'source_domaine': urlparse(url).netloc
            }
        except Exception as e:
            raise Exception(f"Erreur extraction: {str(e)}")
    
    def traduire(self, contenu, titre):
        """Traduit le contenu en français"""
        try:
            titre_traduit = self.translator.translate(titre)
            
            if len(contenu) > 4000:
                morceaux = [contenu[i:i+4000] for i in range(0, len(contenu), 4000)]
                contenu_traduit = ' '.join([self.translator.translate(m) for m in morceaux])
            else:
                contenu_traduit = self.translator.translate(contenu)
            
            return {
                'titre': titre_traduit,
                'contenu': contenu_traduit
            }
        except Exception as e:
            raise Exception(f"Erreur traduction: {str(e)}")
    
    def telecharger_image(self, image_url):
        """Télécharge l'image depuis l'URL"""
        if not image_url:
            return None
        try:
            response = requests.get(image_url, stream=True, timeout=10)
            if response.status_code == 200:
                return Image.open(response.raw)
        except:
            pass
        return None

print("✅ Bot principal créé avec succès !")
