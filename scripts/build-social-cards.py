"""Build metadata-only sharing images with the site's fonts and colours (requires Pillow)."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from html import unescape
import re, os, hashlib
from benchmark_registry import STUDIES

ROOT = Path(__file__).resolve().parents[1]
SCALE = 2
FONT = ROOT / 'assets/fonts'
def font(name, size): return ImageFont.truetype(str(FONT / name), size * SCALE)
# Site card, shared by every page without a card of its own: the name and the tagline of the site header.
site = {
 'site-fr': ('IA & Santé au Travail', 'Initiative indépendante de sécurité de l’IA'),
 'site-en': ('AI & Occupational Health', 'Independent AI safety initiative'),
}
cards = {
 'inrs-fr': ('IA & Santé au Travail', 'PUBLICATIONS · ÉTUDE INRS', ['IA et préconisations', 'médicales'], 'Méthode, résultats et limites · Juin 2026'),
 'inrs-en': ('AI & Occupational Health', 'PUBLICATIONS · INRS STUDY', ['AI and medical', 'recommendations'], 'Methods, findings and limitations · June 2026'),
 'llm-fr': ('IA & Santé au Travail', 'PUBLICATIONS · REVUE GÉNÉRALE', ['LLM et risques', 'psychosociaux au travail'], 'Cadre d’analyse et prévention · Août 2025'),
 'llm-en': ('AI & Occupational Health', 'PUBLICATIONS · NARRATIVE REVIEW', ['LLMs and psychosocial', 'risks at work'], 'Analytical framework and prevention · August 2025'),
 'preprint-fr': ('IA & Santé au Travail', 'PUBLICATIONS · PREPRINT', ['Santé au travail et', 'sécurité de l’IA frontière'], '73 témoignages, grille Gollac, 14 incidents · Décembre 2026'),
 'preprint-en': ('AI & Occupational Health', 'PUBLICATIONS · PREPRINT', ['Occupational health and', 'frontier AI safety'], '73 testimonies, Gollac framework, 14 incidents · December 2026'),
}
output = ROOT / 'assets/images/social'
# Keep the six publication illustrations and the two brand cards intact on incremental builds.
if os.environ.get('REBUILD_BRAND_CARDS') != '1':
 site = {k:v for k,v in site.items() if not (output/(k+'.png')).exists()}
 cards = {k:v for k,v in cards.items() if not (output/(k+'.png')).exists()}
output.mkdir(parents=True, exist_ok=True)
# Site logo (favicon artwork cropped to its disc, faint drop shadow removed).
disc = Image.open(ROOT / 'assets/images/favicon-512.png').convert('RGBA')
disc.putalpha(disc.getchannel('A').point(lambda a: a if a > 24 else 0))
disc = disc.crop(disc.getchannel('A').getbbox())
def logo(size): return disc.resize((size*SCALE,size*SCALE),Image.Resampling.LANCZOS)

# Site card: the logo, the name and the tagline, stacked and centred, in cream on the green of the
# page banners. The name is set with a tight letter-spacing, as in the header, at the largest size
# that leaves 80 px on each side (the English name is longer than the French one).
def spaced(value, face, spacing=-0.012):
 """Pen position of each character, and the total width, with kerning and letter-spacing (in em)."""
 pens, x = [], 0
 for i in range(len(value)):
  pens.append(x); x += face.getlength(value[i:i+2]) - face.getlength(value[i+1:i+2]) + spacing*face.size
 return pens, x - spacing*face.size
for name, (brand, tagline) in site.items():
 im = Image.new('RGB', (1200*SCALE,630*SCALE), '#1f3730'); d=ImageDraw.Draw(im)
 size = 100
 while spaced(brand, font('newsreader-500.ttf',size))[1] > 1040*SCALE: size -= 2
 title, line, mark = font('newsreader-500.ttf',size), font('instrument-sans-400.ttf',42), logo(150)
 pens, width = spaced(brand, title)
 # Heights of the inked text, so that the three elements sit in the middle of the image: 40 px
 # between the logo and the name, 32 px between the baseline of the name and the tagline.
 top, base, (_,line_top,_,line_bottom) = title.getbbox(brand)[1], title.getmetrics()[0], line.getbbox(tagline)
 y = (630*SCALE - (150+40+32)*SCALE - (base-top) - (line_bottom-line_top)) // 2
 im.paste(mark,((1200-150)*SCALE//2,y),mark); y += (150+40)*SCALE - top
 for char, pen in zip(brand, pens): d.text(((1200*SCALE-width)/2+pen,y),char,font=title,fill='#f3efe6')
 y += base + 32*SCALE - line_top
 d.text((600*SCALE,y),tagline,font=line,fill='#d3d3cb',anchor='ma')
 im.resize((1200,630),Image.Resampling.LANCZOS).save(output/(name+'.png'),optimize=True)

# Publication cards: the logo left of the brand name, then a label, a title and a subtitle.
small = logo(48)
for name, (brand, label, lines, subtitle) in cards.items():
 im = Image.new('RGB', (1200*SCALE,630*SCALE), '#f3efe6'); d=ImageDraw.Draw(im)
 def text(x,y,value,size=24,color='#171a18',family='instrument-sans-500.ttf'):
  d.text((x*SCALE,y*SCALE),value,font=font(family,size),fill=color)
 im.paste(small,(64*SCALE,54*SCALE),small)
 text(128,65,brand,32,family='newsreader-500.ttf')
 d.line((64*SCALE,140*SCALE,1136*SCALE,140*SCALE),fill='#c4bfb5',width=SCALE)
 text(64,179,label,17,'#87301f')
 for i,line in enumerate(lines):text(62,230+i*77,line,60)
 text(64,416,subtitle,24,'#5b615b',family='instrument-sans-400.ttf')
 d.line((64*SCALE,525*SCALE,1136*SCALE,525*SCALE),fill='#c4bfb5',width=SCALE)
 text(64,550,'Dr Charles Broutin',21)
 text(860,550,'iasantetravail.com',21,'#87301f')
 im.resize((1200,630),Image.Resampling.LANCZOS).save(output/(name+'.png'),optimize=True)


# Use the actual editorial title as the default. Keep URLs stable across title changes.
def share_path(route):
 return 'page-' + hashlib.sha256(route.encode()).hexdigest()[:16]

def split_title(title):
 for size in range(63, 35, -1):
  face = font('newsreader-500.ttf', size)
  lines = []
  for word in title.split():
   if lines and face.getlength(lines[-1]+' '+word) <= 1056*SCALE:
    lines[-1]+=' '+word
   else:
    lines.append(word)
  if len(lines)<=3 and all(face.getlength(line) <= 1056*SCALE for line in lines):
   return size, lines
 raise ValueError(title)

def build_card(route):
 en = route.startswith('en/')
 path = ROOT / route
 lang = 'en' if en else 'fr'
 doc = path.read_text()
 title = unescape(re.search(r'<title>(.*?)</title>',doc,re.S).group(1)).strip()
 title = re.split(r'\s+[|—]\s+(?:AI & Occupational Health|IA & Santé au Travail|Dr Charles Broutin|Charles Broutin)$',title)[0]
 category = route.removeprefix('en/').split('/')[0]
 labels = {'lecture':'Lectures','reading':'Reading','research':'Research','recherche':'Recherche',
           'benchmark':'Benchmarks', 'publications':'Publications','observatoire':'Observatoire','observatory':'Observatory',
           'recommandations':'Prévention','recommendations':'Prevention','comprendre':'Comprendre','understand':'Understand',
           'outils':'Outils','tools':'Tools','datasets':'Datasets','donnees':'Données'}
 label = labels.get(category,'AI & work' if en else 'IA et travail')
 subtitle = 'Occupational health and AI safety' if en else 'Santé au travail et sécurité de l’IA'
 if route in ['benchmark/medecin-du-travail/index.html','en/benchmark/occupational-physician/index.html']:
  title = 'Can AI reason through a case in occupational medicine?' if en else 'Une IA sait-elle raisonner en médecine du travail ?'
  d = STUDIES['physician']
  subtitle = ('{models} models · {configurations} configurations · {cases} fictional French cases' if en else '{models} modèles · {configurations} configurations · {cases} cas fictifs').format(**d)
  label = 'BenchMedTrav · V1'
 if route in ['benchmark/employeur/index.html','en/benchmark/employer/index.html']:
  title = 'Do AI assistants recommend occupational health advice during workplace change?' if en else 'Changement au travail, l’IA pense-t-elle à la médecine du travail ?'
  label = 'BenchMedTrav · Employer' if en else 'BenchMedTrav · Employeur'
  subtitle = ('81 of 135 responses · 9 fictional scenarios in France' if en else '81 réponses sur 135 · 9 scénarios fictifs en France')
 if route in ['benchmark/droit-lean/index.html','en/benchmark/law-lean/index.html']:
  title = 'Do legal texts improve AI decisions in occupational health?' if en else 'Les textes de loi améliorent-ils les réponses des modèles ?'
  subtitle = ('Second study · {models} models · {cases} cases · 4 conditions' if en else 'Deuxième campagne · {models} modèles · {cases} cas · 4 conditions').format(**STUDIES['law'])
 if 'workplacebench/' in route:
  subtitle = 'Exploratory protocol · 3 pairs of fictional scenarios' if en else 'Protocole exploratoire · 3 paires de scénarios fictifs'
 if 'occupational-health-ai-safety-issue/' in route or 'sante-au-travail-enjeu-securite-ia/' in route:
  title = 'Occupational Health Is an AI Safety Issue'
  label = 'JOEM · Editorial' if en else 'JOEM · Éditorial'
  subtitle = 'Charles Broutin & Pouran D. Faghri · 2026'
 size, lines = split_title(title)
 key = share_path(route)
 if (output/(key+'.png')).exists() and os.environ.get('SKIP_EXISTING_CARDS')=='1': return
 im = Image.new("RGB",(1200*SCALE,630*SCALE),"#f3efe6")
 d = ImageDraw.Draw(im)
 def paint(x,y,value,size,color='#171a18',family='instrument-sans-500.ttf'):
  face = font(family,size)
  assert x + face.getlength(value)/SCALE <= 1148, (route, value)
  d.text((x*SCALE,y*SCALE),value,font=face,fill=color,anchor="lt")
 im.paste(small,(64*SCALE,50*SCALE),small)
 paint(130,61,'AI & Occupational Health' if en else 'IA & Santé au Travail',32,'#1f3730','newsreader-500.ttf')
 for pos in (135,527):
  d.line((64*SCALE,pos*SCALE,1136*SCALE,pos*SCALE),fill='#c4bfb5',width=SCALE)
 paint(65,171,label.upper(),19,'#87301f')
 for i,line in enumerate(lines):
  paint(62,228+i*(size+9),line,size,'#1f3730','newsreader-500.ttf')
 paint(65,460,subtitle,25,'#494f49')
 paint(65,561,'Dr Charles Broutin',21)
 paint(870,561,'iasantetravail.com',21,'#87301f')
 # Limited palette keeps text sharp and files small.
 im.resize((1200,630),Image.Resampling.LANCZOS).quantize(colors=192,method=Image.Quantize.FASTOCTREE,dither=Image.Dither.NONE).save(output/(key+'.png'),optimize=True)

if __name__ == '__main__':
 paths = re.findall(r'(?:fr|en|file): "([^"]*index.html)"',(ROOT/'scripts/indexing-scope.mjs').read_text())
 count = len(site) + len(cards)
 for route in paths:
  if route in ('index.html','en/index.html') or re.search('/(?:ia-preconisations-medicales|ai-medical-recommendations|llm-risques-psychosociaux|llm-psychosocial-risks|sante-travail-securite-modeles-frontieres|occupational-health-frontier-ai-safety)/',route): continue
  if os.environ.get('PARTIAL_BUILD') == '1' and (not (ROOT/route).exists() or 'http-equiv="refresh"' in (ROOT/route).read_text()): continue
  build_card(route)
  count += 1
 print(f'Built {count} social cards.')
