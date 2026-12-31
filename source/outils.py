"""Les quatre gestes autorisés sur la galerie. Rien d'autre ne modifie le site.

    python3 source/outils.py lister
    python3 source/outils.py ajouter PHOTO "Titre" ANNEE CATEGORIE "Phrase de présentation."
    python3 source/outils.py retirer SLUG
    python3 source/outils.py corriger SLUG CHAMP "Nouvelle valeur"      (CHAMP : titre, annee, categorie, phrase)

Chaque geste vérifie ses entrées, met à jour source/oeuvres.json et les images, puis refabrique les pages.
Il ne publie rien : la mise en ligne passe par un commit sur une branche, puis une validation humaine.
"""
import json, os, re, subprocess, sys, unicodedata

ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.environ.get('LOUKO_RACINE') or os.path.dirname(ICI)   # LOUKO_RACINE sert aux essais
DONNEES = os.path.join(RACINE, 'source', 'oeuvres.json')
CATEGORIES = ('montagne', 'mer', 'arbres', 'animaux')
PROTEGEES = ('calanque-verte', 'falaise-bleue')   # utilisées par l'accueil et le menu
CHAMPS = ('titre', 'annee', 'categorie', 'phrase')
MAX_OCTETS = 25 * 1024 * 1024


class Refus(Exception):
    """Demande refusée, avec une phrase lisible à renvoyer à la personne."""


def _lire():
    with open(DONNEES, encoding='utf-8') as f:
        return json.load(f)


def _ecrire(oeuvres):
    with open(DONNEES, 'w', encoding='utf-8') as f:
        f.write(json.dumps(oeuvres, ensure_ascii=False, indent=1) + '\n')


def _fabriquer():
    subprocess.run([sys.executable, os.path.join(RACINE, 'source', 'build.py')], check=True)


def _slug(titre):
    s = unicodedata.normalize('NFKD', titre).encode('ascii', 'ignore').decode().lower()
    s = re.sub(r'^(le|la|les|l|un|une|des)\b[\s\']*', '', s)
    s = re.sub(r'[^a-z0-9]+', '-', s).strip('-')
    if not s:
        raise Refus('Le titre ne contient aucune lettre utilisable.')
    return s[:60]


def _verifier(champ, valeur):
    valeur = ' '.join(str(valeur).split())
    if champ == 'titre' and not 2 <= len(valeur) <= 80:
        raise Refus('Le titre doit faire entre 2 et 80 caractères.')
    if champ == 'annee' and not re.fullmatch(r'(19|20)\d\d', valeur):
        raise Refus("L'année doit s'écrire en quatre chiffres, par exemple 2026.")
    if champ == 'categorie' and valeur not in CATEGORIES:
        raise Refus('La catégorie doit être : ' + ', '.join(CATEGORIES) + '.')
    if champ == 'phrase' and not 10 <= len(valeur) <= 240:
        raise Refus('La phrase de présentation doit faire entre 10 et 240 caractères.')
    return valeur


def lister():
    return [{k: o[k] for k in ('slug',) + CHAMPS} for o in _lire()]


def ajouter(photo, titre, annee, categorie, phrase):
    from PIL import Image, ImageOps
    titre, annee = _verifier('titre', titre), _verifier('annee', annee)
    categorie, phrase = _verifier('categorie', categorie), _verifier('phrase', phrase)
    oeuvres, slug = _lire(), _slug(titre)
    if any(o['slug'] == slug for o in oeuvres):
        raise Refus(f'Une œuvre porte déjà ce nom ({slug}). Choisissez un autre titre ou corrigez celle qui existe.')
    if not os.path.isfile(photo):
        raise Refus('Photo introuvable.')
    if os.path.getsize(photo) > MAX_OCTETS:
        raise Refus('Photo trop lourde (plus de 25 Mo).')
    try:
        im = ImageOps.exif_transpose(Image.open(photo)).convert('RGB')
    except Exception:
        raise Refus("Ce fichier n'est pas une image lisible.")
    if max(im.size) < 1000:
        raise Refus(f'Photo trop petite ({im.size[0]} × {im.size[1]}). Envoyez-la « en document » pour garder la qualité.')
    dossier = os.path.join(RACINE, 'img', 'oeuvres')
    a = im.copy(); a.thumbnail((1600, 1600)); a.save(f'{dossier}/{slug}.jpg', quality=82, optimize=True, progressive=True)
    b = im.copy(); b.thumbnail((640, 640)); b.save(f'{dossier}/{slug}-petit.jpg', quality=80, optimize=True, progressive=True)
    oeuvres.append(dict(slug=slug, titre=titre, annee=annee, categorie=categorie, phrase=phrase, source=os.path.basename(photo)))
    _ecrire(oeuvres); _fabriquer()
    return {'fait': 'ajout', 'slug': slug, 'page': f'oeuvres/{slug}.html', 'total': len(oeuvres)}


def retirer(slug):
    oeuvres = _lire()
    if slug in PROTEGEES:
        raise Refus("Cette œuvre sert à la page d'accueil. La retirer demande de revoir l'accueil : voyez avec Piotr.")
    if not any(o['slug'] == slug for o in oeuvres):
        raise Refus(f'Aucune œuvre ne porte cet identifiant ({slug}).')
    oeuvres = [o for o in oeuvres if o['slug'] != slug]
    for chemin in (f'img/oeuvres/{slug}.jpg', f'img/oeuvres/{slug}-petit.jpg', f'oeuvres/{slug}.html'):
        chemin = os.path.join(RACINE, chemin)
        if os.path.exists(chemin):
            os.remove(chemin)
    _ecrire(oeuvres); _fabriquer()
    return {'fait': 'retrait', 'slug': slug, 'total': len(oeuvres)}


def corriger(slug, champ, valeur):
    if champ not in CHAMPS:
        raise Refus('On peut corriger : ' + ', '.join(CHAMPS) + '.')
    valeur, oeuvres = _verifier(champ, valeur), _lire()
    for o in oeuvres:
        if o['slug'] == slug:
            avant, o[champ] = o[champ], valeur
            _ecrire(oeuvres); _fabriquer()
            return {'fait': 'correction', 'slug': slug, 'champ': champ, 'avant': avant, 'apres': valeur}
    raise Refus(f'Aucune œuvre ne porte cet identifiant ({slug}).')


GESTES = {'lister': (lister, 0), 'ajouter': (ajouter, 5), 'retirer': (retirer, 1), 'corriger': (corriger, 3)}

if __name__ == '__main__':
    nom, args = (sys.argv[1] if len(sys.argv) > 1 else ''), sys.argv[2:]
    if nom not in GESTES or len(args) != GESTES[nom][1]:
        sys.exit(__doc__)
    try:
        print(json.dumps(GESTES[nom][0](*args), ensure_ascii=False, indent=1))
    except Refus as e:
        sys.exit('Refusé : ' + str(e))
