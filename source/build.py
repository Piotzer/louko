"""Fabrique le site à partir de source/oeuvres.json.
Usage : python3 source/build.py [dossier de sortie]   (par défaut : la racine du dépôt)
Les images déjà présentes dans img/ sont réutilisées ; rien n'est recalculé si elles existent."""
import os, sys, html, json, shutil
ICI=os.path.dirname(os.path.abspath(__file__)); RACINE=os.path.dirname(ICI)
OUT=os.path.abspath(sys.argv[1]) if len(sys.argv)>1 else RACINE
os.makedirs(OUT+'/img/oeuvres',exist_ok=True); os.makedirs(OUT+'/oeuvres',exist_ok=True); os.makedirs(OUT+'/img/etapes',exist_ok=True)
W=[(o.get('source',''),o['slug'],o['titre'],o['annee'],o['categorie'],o['phrase']) for o in json.load(open(ICI+'/oeuvres.json',encoding='utf-8'))]
TAGS=[('tout','Tout'),('montagne','Montagne'),('mer','Mer'),('arbres','Arbres'),('animaux','Animaux')]
if OUT!=RACINE:  # sortie ailleurs : on recopie les images du dépôt
    shutil.copytree(RACINE+'/img',OUT+'/img',dirs_exist_ok=True)
for f,slug,*_ in W:
    for suffixe in ('','-petit'):
        if not os.path.exists(f'{OUT}/img/oeuvres/{slug}{suffixe}.jpg'): sys.exit(f'Image manquante : img/oeuvres/{slug}{suffixe}.jpg')
E=html.escape
CSS='''<link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family=Instrument+Serif&family=Inter:wght@400;500;600&display=swap" rel="stylesheet"><link rel="stylesheet" href="{r}style.css?v=3">'''
def page(title,desc,body,r=''):
    nav=f'''<header class="top"><a class="logo" href="{r}index.html">Louko</a><nav><a href="{r}galerie.html">Galerie</a><a href="{r}oeuvres/calanque-verte.html">Processus</a><a href="{r}a-propos.html">À propos</a><a href="{r}index.html#contact">Contact</a><a class="ig" href="https://www.instagram.com/louko.fr/">Instagram</a></nav></header>'''
    foot='<footer><span>© Louko · tous les dessins sont protégés, reproduction interdite sans accord</span><span><a href="https://www.instagram.com/louko.fr/">Instagram</a> · <a href="'+r+'mentions-legales.html">Mentions légales</a></span></footer>'
    return f'<!DOCTYPE html><html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{E(title)}</title><meta name="description" content="{E(desc)}">{CSS.format(r=r)}</head><body>{nav}<main>{body}</main>{foot}</body></html>'
def card(w,r=''):
    f,slug,t,y,tag,_=w
    return f'<a class="card" data-tag="{tag}" href="{r}oeuvres/{slug}.html"><img loading="lazy" src="{r}img/oeuvres/{slug}-petit.jpg" alt="{E(t)}"><span class="t">{E(t)}</span><span class="m">Crayons de couleur · {y}</span></a>'
STEPS=[('etape-1-feuille','20 juillet · le tracé léger'),('etape-2-feuille','20 juillet · ciel et premiers pins'),('etape-3-feuille','28 juillet · la falaise prend forme'),('etape-4-feuille','28 juillet · le torrent bleu')]
CARNET='<section class="wrap carnet" id="carnet"><h2>Dans le carnet</h2><p>Les mêmes étapes, sans recadrage : le carnet à spirale tel qu’il est posé sur le bureau.</p><div class="carnet-grid"><figure><img loading="lazy" src="../img/etapes/carnet-1.jpg" alt="Le carnet, 20 juillet · le tracé léger"><figcaption>20 juillet · le tracé léger</figcaption></figure><figure><img loading="lazy" src="../img/etapes/carnet-2.jpg" alt="Le carnet, 20 juillet · ciel et premiers pins"><figcaption>20 juillet · ciel et premiers pins</figcaption></figure><figure><img loading="lazy" src="../img/etapes/carnet-3.jpg" alt="Le carnet, 28 juillet · la falaise prend forme"><figcaption>28 juillet · la falaise prend forme</figcaption></figure><figure><img loading="lazy" src="../img/etapes/carnet-4.jpg" alt="Le carnet, 28 juillet · le torrent bleu"><figcaption>28 juillet · le torrent bleu</figcaption></figure></div></section>'  # vue « carnet » non détourée (source/etapes/carnet-N.jpg)
latest=[W[i] for i in (0,4,7,12,8,9,5,3) if i<len(W)]
home=f'''<section class="hero"><img src="img/oeuvres/falaise-bleue.jpg" alt="Falaise bleue au-dessus d'une mer turquoise, ciel rose"><div><h1>Montagnes, mer et pins, dessinés à la main</h1><p>Louko dessine des paysages aux couleurs franches : neige bleue, ciels roses, calanques et pins parasols.</p><p class="btns"><a class="btn" href="galerie.html">Voir la galerie</a><a class="btn alt" href="oeuvres/calanque-verte.html">Comment naît un dessin</a></p></div></section>
<section class="wrap"><div class="row"><h2>Dernières œuvres</h2><a href="galerie.html">Toute la galerie</a></div><div class="grid">{''.join(card(w) for w in latest)}</div></section>
<section class="blue"><div class="wrap"><h2>De la feuille blanche au dessin fini</h2><div class="steps">{''.join(f'<figure><img loading="lazy" src="img/etapes/{s}.jpg" alt="{E(l)}"><figcaption>{E(l)}</figcaption></figure>' for s,l in STEPS)}<figure><img loading="lazy" src="img/oeuvres/calanque-verte-petit.jpg" alt="La calanque verte terminée"><figcaption>Terminé</figcaption></figure></div><p class="more"><a href="oeuvres/calanque-verte.html#carnet">Voir les étapes dans le carnet</a></p></div></section>
<section class="pink" id="contact"><div class="wrap row"><div><h2>Écrire à Louko</h2><p>Une question sur un dessin, une commande, une exposition : écrivez à <a href="mailto:louko@louko.fr"><strong>louko@louko.fr</strong></a> ou par message sur Instagram.</p></div></div></section>'''
open(OUT+'/index.html','w',encoding='utf-8').write(page('Louko · dessins de paysages','Paysages dessinés à la main par Louko : montagnes enneigées, calanques, pins et ciels roses.',home))
gal=f'''<section class="wrap"><h1>Galerie</h1><p class="lead">{len(W)} dessins. Cliquez sur une œuvre pour la voir en grand et découvrir ses étapes.</p><div class="filters">{''.join(f'<button type="button" data-f="{k}"{" aria-pressed=\"true\"" if k=="tout" else " aria-pressed=\"false\""}>{l}</button>' for k,l in TAGS)}</div><div class="masonry">{''.join(card(w) for w in W)}</div></section>
<script>{{const b=document.querySelectorAll('.filters button');b.forEach(x=>x.addEventListener('click',()=>{{b.forEach(y=>y.setAttribute('aria-pressed',y===x));const f=x.dataset.f;document.querySelectorAll('.masonry .card').forEach(c=>c.hidden=!(f==='tout'||c.dataset.tag===f))}}))}}</script>'''
open(OUT+'/galerie.html','w',encoding='utf-8').write(page('Galerie · Louko','Tous les dessins de Louko.',gal))
for i,w in enumerate(W):
    f,slug,t,y,tag,short=w
    steps=''
    if slug=='calanque-verte':
        steps='<section class="wrap"><h2>Les étapes</h2><div class="steps">'+''.join(f'<figure><img loading="lazy" src="../img/etapes/{s}.jpg" alt="{E(l)}"><figcaption>{E(l)}</figcaption></figure>' for s,l in STEPS)+'</div></section>'+CARNET
    prev=W[i-1]; nxt=W[(i+1)%len(W)]
    body=f'''<section class="work"><div class="wrap work-in"><img src="../img/oeuvres/{slug}.jpg" alt="{E(t)}"><div><a href="../galerie.html">Retour à la galerie</a><h1>{E(t)}</h1><p>{E(short)}</p><dl><dt>Technique</dt><dd>Crayons de couleur sur papier</dd><dt>Année</dt><dd>{y}</dd><dt>Original</dt><dd><a href="../index.html#contact">Nous contacter</a></dd></dl><p class="nav2"><a href="{prev[1]}.html">← {E(prev[2])}</a><a href="{nxt[1]}.html">{E(nxt[2])} →</a></p></div></div></section>{steps}
<section class="pink"><div class="wrap narrow"><h2>Commentaires</h2><div id="commentaires" data-page="{slug}" data-titre="{E(t)}"><p>Les commentaires arrivent bientôt. En attendant, laissez un mot à Louko sur Instagram.</p></div></div></section>'''
    open(f'{OUT}/oeuvres/{slug}.html','w',encoding='utf-8').write(page(f'{t} · Louko',short,body,'../'))
apropos='<section class="wrap narrow"><h1>À propos de Louko</h1><p>Texte à écrire avec Louko : ce qui l’attire dans la montagne et la Méditerranée, ses crayons, depuis quand elle dessine.</p></section>'
open(OUT+'/a-propos.html','w',encoding='utf-8').write(page('À propos · Louko','Qui est Louko.',apropos))
ml='<section class="wrap narrow"><h1>Mentions légales</h1><p><strong>Éditeur</strong> : Louko, site personnel d’artiste. Contact : <a href="mailto:louko@louko.fr">louko@louko.fr</a>.</p><p><strong>Hébergeur</strong> : GitHub, Inc. (GitHub Pages), 88 Colin P. Kelly Jr. Street, San Francisco, CA 94107, États-Unis.</p><p><strong>Cookies</strong> : ce site ne dépose aucun cookie et ne collecte aucune donnée personnelle.</p><p><strong>Droits</strong> : tous les dessins reproduits ici appartiennent à Louko. Toute reproduction est interdite sans son accord écrit.</p></section>'
open(OUT+'/mentions-legales.html','w',encoding='utf-8').write(page('Mentions légales · Louko','Mentions légales du site Louko.',ml))
open(OUT+'/style.css','w',encoding='utf-8').write(open(ICI+'/style.css',encoding='utf-8').read())
