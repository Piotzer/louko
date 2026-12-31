"""Essais des quatre gestes, sur une copie du site dans un dossier temporaire.
Usage : python3 source/essais.py      (ne touche jamais au vrai site)"""
import filecmp, json, os, shutil, subprocess, sys, tempfile

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
tmp = tempfile.mkdtemp()
copie = os.path.join(tmp, 'site')
shutil.copytree(RACINE, copie, ignore=shutil.ignore_patterns('.git'))
env = dict(os.environ, LOUKO_RACINE=copie)
ok = True


def geste(*args):
    r = subprocess.run([sys.executable, os.path.join(copie, 'source', 'outils.py'), *args], env=env, capture_output=True, text=True)
    return r.returncode, (r.stdout + r.stderr).strip()


def verifier(nom, condition):
    global ok
    ok = ok and bool(condition)
    print(('réussi  ' if condition else 'ÉCHEC   ') + nom)


def identique():
    pages = ['index.html', 'galerie.html', 'a-propos.html', 'mentions-legales.html', 'style.css']
    pages += ['oeuvres/' + f for f in os.listdir(os.path.join(RACINE, 'oeuvres'))]
    return all(os.path.exists(os.path.join(copie, p)) and filecmp.cmp(os.path.join(RACINE, p), os.path.join(copie, p), shallow=False) for p in pages) \
        and sorted(os.listdir(os.path.join(copie, 'oeuvres'))) == sorted(os.listdir(os.path.join(RACINE, 'oeuvres')))


from PIL import Image
grande, petite = os.path.join(tmp, 'lac.jpg'), os.path.join(tmp, 'vignette.jpg')
Image.new('RGB', (2400, 1800), (120, 170, 230)).save(grande)
Image.new('RGB', (400, 300), (120, 170, 230)).save(petite)

subprocess.run([sys.executable, os.path.join(copie, 'source', 'build.py')], check=True)
verifier('refabriquer sans rien changer redonne le site actuel, octet pour octet', identique())

code, sortie = geste('lister')
verifier('lister renvoie 20 œuvres', code == 0 and len(json.loads(sortie)) == 20)

code, sortie = geste('ajouter', grande, 'Le lac gelé', '2026', 'montagne', 'Un lac pris par la glace, bordé de sapins bleus.')
verifier('ajouter crée la page, les deux images et la carte dans la galerie', code == 0
         and os.path.exists(copie + '/oeuvres/lac-gele.html') and os.path.exists(copie + '/img/oeuvres/lac-gele-petit.jpg')
         and Image.open(copie + '/img/oeuvres/lac-gele.jpg').size == (1600, 1200)
         and 'oeuvres/lac-gele.html' in open(copie + '/galerie.html', encoding='utf-8').read()
         and '21 dessins' in open(copie + '/galerie.html', encoding='utf-8').read())
verifier('ajouter deux fois le même titre est refusé', geste('ajouter', grande, 'Le lac gelé', '2026', 'montagne', 'Un lac pris par la glace, bordé de sapins bleus.')[0] != 0)
verifier('une photo trop petite est refusée', geste('ajouter', petite, 'Vignette', '2026', 'mer', 'Une image bien trop petite pour le site.')[0] != 0)
verifier('une catégorie inconnue est refusée', geste('ajouter', grande, 'Autre', '2026', 'voitures', 'Une catégorie qui ne figure pas dans la liste.')[0] != 0)
verifier('du HTML dans un titre est neutralisé', geste('corriger', 'lac-gele', 'titre', '<b>Le lac</b>')[0] == 0
         and '<b>Le lac</b>' not in open(copie + '/oeuvres/lac-gele.html', encoding='utf-8').read())

code, sortie = geste('corriger', 'pintade', 'annee', '2024')
verifier('corriger change un seul champ', code == 0 and json.loads(sortie)['avant'] == '2023' and '<dd>2024</dd>' in open(copie + '/oeuvres/pintade.html', encoding='utf-8').read())
verifier('corriger un champ interdit est refusé', geste('corriger', 'pintade', 'slug', 'autre')[0] != 0)
geste('corriger', 'pintade', 'annee', '2023')

verifier('retirer une œuvre de la page d\'accueil est refusé', geste('retirer', 'calanque-verte')[0] != 0)
verifier('retirer un identifiant inconnu est refusé', geste('retirer', '../index')[0] != 0)
code, sortie = geste('retirer', 'lac-gele')
verifier('retirer supprime la page et les images', code == 0 and not os.path.exists(copie + '/oeuvres/lac-gele.html') and not os.path.exists(copie + '/img/oeuvres/lac-gele.jpg'))
verifier('après ajout puis retrait, le site est revenu à l\'identique', identique())

shutil.rmtree(tmp)
print('\nTout est bon.' if ok else '\nAu moins un essai a échoué.')
sys.exit(0 if ok else 1)
