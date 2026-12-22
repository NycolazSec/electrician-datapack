<p align="center">
  <img src="docs/fr/banner.png" alt="Électricien Réaliste : datapack et resource pack Minecraft Java 26.3 et 26.4">
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Minecraft-Java%2026.3%20%7C%2026.4-62B47A?style=flat-square" alt="Minecraft Java 26.3, 26.4">
  <img src="https://img.shields.io/badge/data%20pack-121%E2%80%93129-4C8BF5?style=flat-square" alt="Data pack 121 à 129">
  <img src="https://img.shields.io/badge/resource%20pack-97.1%E2%80%93104-4C8BF5?style=flat-square" alt="Resource pack 97.1 à 104">
  <img src="https://img.shields.io/badge/serveur-Vanilla%20%7C%20Paper%20%7C%20Purpur-F5B62E?style=flat-square" alt="Vanilla, Paper, Purpur">
  <img src="https://img.shields.io/badge/langue-Fran%C3%A7ais%20%7C%20English-9AA6B8?style=flat-square" alt="Français, English">
</p>

<p align="center">
  <a href="https://github.com/NycolazSec/electrician-datapack/raw/main/dist/ElectricienRealiste_DP.zip"><b>⬇ Datapack</b></a>
  &nbsp;·&nbsp; <a href="https://github.com/NycolazSec/electrician-datapack/raw/main/dist/ElectricienRealiste_RP.zip"><b>⬇ Resource pack</b></a>
  &nbsp;·&nbsp; <a href="#installation">Installation</a>
  &nbsp;·&nbsp; <a href="#mise-en-service-rapide">Mise en service</a>
  &nbsp;·&nbsp; <a href="#construire-depuis-les-sources">Sources</a>
  &nbsp;·&nbsp; <a href="README.md">English</a>
</p>

**Électricien Réaliste** transforme Minecraft en simulateur d'électricien, sans aucun mod.
Tu câbles des boutons et des voyants sur un automate, tu le programmes en ladder sur un vrai logiciel
dessiné et cliquable, et tu alimentes le tout par un réseau HTB / HTA / BT triphasé avec ses transformateurs,
ses armoires et ses départs moteurs. Les protections réagissent comme en vrai : surcharge, court-circuit,
rotor bloqué, défaut d'isolement. Chaque appareil a ses bruitages. Pour intervenir en sécurité, il faut consigner.

Tout le pack existe en **français et en anglais** : une commande change la langue de tous les messages,
menus, objets et affichages des appareils.

---

## AutoLadder, le logiciel de programmation

<img src="docs/fr/software.png" alt="Le logiciel AutoLadder avec un programme d'auto-maintien en ligne, et les palettes de contacts et de bobines">

- **Schéma ladder dessiné** grâce à une police graphique : on clique directement sur une case pour y poser un symbole.
- **Palettes de symboles** : contacts NO / NF sur les entrées, sorties, bits internes, tempos et compteurs ;
  bobines, set / reset, télérupteur, tempo travail, compteur, remises à zéro.
- **Branches en parallèle** (OU) reliées automatiquement.
- **Barre d'outils** : transférer PC → API, lire API → PC, RUN / STOP, choix de l'automate, exemples, aide, effacer.
- **Visualisation en ligne** : quand le programme du PC est celui qui tourne dans l'API, les contacts passants
  et les bobines actives s'allument en vert, avec les voyants des entrées / sorties en bas.
- **Écran de supervision** au-dessus du PC, qui affiche le même schéma.
- **7 programmes d'exemple** : auto-maintien, inverseur de sens, étoile-triangle, clignoteur, minuterie d'escalier,
  convoyeur avec comptage, télérupteur va-et-vient.

L'automate exécute un cycle par tick : lecture des entrées, 8 réseaux de 5 cases sur 2 lignes, écriture des sorties.
Chaque automate a 16 entrées (I1 à I16) et 16 sorties (Q1 à Q16), plus 8 bits internes, 8 tempos et 8 compteurs.

## Le schéma de l'installation

- **Une interface dessinée** : tous les écrans du pack (schéma, réglages des appareils, choix des bornes,
  noms, catalogue, menu) partagent le même tableau de bord sombre à bandeau de chantier jaune et noir, avec
  une icône pour chaque appareil, un voyant d'état coloré, des jauges de charge et de vrais boutons.
- **La vue pieuvre** : clic droit sur un appareil avec l'outil **Schéma** (ou Échap → ⚡ Électricien Réaliste →
  Schéma). L'appareil est au centre, dans une carte avec son icône, son nom, son état et sa jauge de charge ;
  au-dessus, le fil d'Ariane de son alimentation (⌂ › poste source › transformateur › TGBT…) ; en dessous, ses
  tentacules (**ALIMENTE**) : tout ce qu'il alimente ou commande, avec leur nom et leur état. Clique un
  tentacule ou un maillon du fil d'Ariane pour le centrer, **▲** pour remonter à son amont, **⌂** pour voir les
  sources et les coffrets du réseau public.
- **Associer en un clic** : sous la pieuvre, la rubrique **À BRANCHER ICI** propose avec des boutons **+** les
  8 appareils les plus proches que l'appareil du centre peut alimenter ou commander : un coffret sous un
  coffret ou un transformateur, un automate ou une charge sous un coffret, un bouton ou un voyant sous un
  automate (sur sa première borne libre)… Un clic, c'est branché.
- **Onglet Liste** : tous les appareils chargés en schéma unifilaire, une ligne par appareil : poste source →
  poste HTA et ses cellules → transformateur → TGBT → coffrets → automate → entrées et sorties, avec les
  charges câblées en direct sous leur coffret. Chaque ligne affiche l'état (sous tension, ouvert, déclenché,
  consigné, fusibles fondus…) et le courant des tableaux ou la charge des transformateurs. L'appareil
  sélectionné est surligné.
- **Branche depuis le schéma** : **⚡ Brancher**, puis choisis l'amont parmi les boutons **⚡** (l'actuel est
  coché ✔) ou clique-le dans le schéma. Un coffret
  se branche sur un TGBT ou un autre coffret, un transformateur ou le réseau public BT ; un automate sur son
  coffret (son PC et ses entrées / sorties le suivent) ; un bouton ou un voyant sur un automate, puis sur une
  borne I1 à I16 ou Q1 à Q16 ; une lampe, un radiateur ou un démarreur sur une sortie d'automate ou directement
  sur un coffret ; un transformateur sur un poste source ou le réseau HTA ; un CPI sur son transformateur. Les
  boucles et les cascades de plus de trois coffrets sont refusées.
- **À la pose d'un appareil, le schéma s'ouvre** avec l'appareil prêt à brancher. Ferme-le pour garder le
  branchement proposé par le pack (automate, TGBT ou transformateur le plus proche).
- **Noms** : chaque appareil peut recevoir un nom de 24 caractères au plus, affiché dans le schéma, sur
  l'étiquette des entrées, des sorties et des bornes de recharge, et sur l'écran des coffrets. Un opérateur le
  tape dans le schéma. Tout joueur peut renommer une étiquette (name tag) à l'enclume et faire un clic droit
  avec sur l'appareil ; un appareil renommé à l'enclume avant d'être posé garde son nom.
- **16 réseaux** : jusqu'à 16 coffrets et automates, chaque automate avec 16 entrées et 16 sorties.

Le tournevis garde les réglages : calibre, courbe, Ir, pouvoir de coupure, puissance du transformateur, régime
de neutre.

## Le réseau électrique

<img src="docs/fr/grid.png" alt="Chaîne poste source, transformateur, coffret BT et récepteurs, avec les protections de chaque étage">

- **Poste source** HTB / HTA 63 kV → 20 kV, avec interrupteur HTA.
- **Transformateur** HTA / BT 20 kV → 400 V, de 25 à 2500 kVA, avec fusibles HTA et disjoncteur BT général.
  Trop chargé, il chauffe puis déclenche et coupe tout l'aval.
- **Coffret BT modulaire** : disjoncteur 4 pôles sur rail DIN de 10 à 125 A, courbe B, C ou D (magnétique à 5, 10
  ou 20 In), pouvoir de coupure de 3 à 25 kA, et bloc différentiel 30 mA, 300 mA ou sans
  (Maj + clic droit pour le tester). Déclenchement thermique en cas de surcharge, magnétique et instantané en
  cas de court-circuit.
- **TGBT** : disjoncteur de puissance en boîtier moulé de 100 à 630 A, réglage long retard Ir de 0,7 à 1 In,
  pouvoir de coupure Icu de 25 à 100 kA, bloc Vigi en option.
- **TGBT → coffrets divisionnaires** : dans le schéma, un coffret (ou une armoire) se branche sur son amont : un
  transformateur ou le TGBT d'un autre réseau (ou un autre coffret). Le coffret n'est sous
  tension que si ce TGBT est fermé, et le TGBT porte la charge de tous ses coffrets. Une surcharge ou un
  court-circuit sur un coffret ne coupe que ce coffret (sélectivité) ; si son disjoncteur ne peut pas couper le
  défaut, c'est le TGBT qui le coupe. L'Icc au coffret tient compte du câble depuis le TGBT. Un coffret posé
  près d'un TGBT est alimenté par lui par défaut. Jusqu'à trois niveaux (TGBT → coffret → sous-coffret).
- **Un coffret n'a pas besoin d'automate** : son numéro est celui du réseau qu'il alimente. À la pose, il prend
  le réseau de l'automate le plus proche seulement si aucun autre tableau ne l'alimente déjà, sinon un réseau
  libre.
- **Courant de court-circuit et pouvoir de coupure** : chaque tableau calcule son Icc présumé à partir de la
  puissance du transformateur et de la longueur du câble, et l'affiche sur son écran. Si l'Icc dépasse l'Icu du
  disjoncteur, il explose et c'est l'amont qui coupe ; entre Ics et Icu, il coupe mais doit être remplacé.
- **Régimes de neutre** réglés sur le transformateur (le réseau public est en TT) :
  TT (seul le différentiel élimine un défaut d'isolement), TN-S (le défaut est un court-circuit éliminé par le
  magnétique si le câble n'est pas trop long), TN-C (PEN, différentiel inopérant, interdit sous 10 mm²) et IT
  (le **contrôleur permanent d'isolement** sonne au premier défaut, le second défaut déclenche).
- **Triphasé 400 V** (L1 L2 L3 N PE) : moteurs, convoyeur et borne sont triphasés ; luminaires, radiateurs et
  automates sont répartis sur une phase. Le disjoncteur voit la phase la plus chargée et le neutre porte le
  déséquilibre : la pince ampèremétrique donne I1, I2, I3 et IN.
- **Vraies charges** : luminaire 80 W, convoyeur 750 W, moteur 1,5 kW (3,3 A) avec courant d'appel au démarrage,
  radiateur 2 kW, borne de recharge VE 22 kW (3 × 32 A).
- **Défauts** : de l'eau sur un appareil sous tension provoque un court-circuit ; démonter un appareil HTA / HTB
  sans consigner provoque un arc électrique.
- La **pince ampèremétrique** affiche le courant, le calibre et la charge du transformateur.

## Cellules HTA et téléconduite

- **Cellules HTA modulaires** à isolement dans l'air (2 blocs de haut), avec synoptique, voyants de présence de
  tension VPIS, indicateur de position et sectionneur de terre. Les cellules qui portent le même numéro de poste
  partagent le jeu de barres.
  - **IM interrupteur** : relie le jeu de barres au départ d'un poste source ou au jeu de barres d'un autre poste
    HTA. Plusieurs postes reliés forment une **boucle** alimentable par l'un ou l'autre bout.
  - **QM interrupteur-fusibles** : alimente un transformateur ; un défaut sur le transformateur fond les
    fusibles HTA et le percuteur ouvre l'interrupteur.
  - **DM disjoncteur** : alimente un transformateur, avec un relais I> réglable (seuil de 2 à 30 A, temporisation
    de 0,2 à 2 s) et un déclenchement instantané sur court-circuit.
  - **CM mesure** : tension du jeu de barres et puissance appelée par le poste.
- **Verrouillages** : pas de mise à la terre sur un appareil fermé, pas de fermeture sur la terre, cadenas.
  Fermer le sectionneur de terre sur un câble encore sous tension provoque un **défaut à la terre** : le départ
  du poste source déclenche.
- **Pupitre de téléconduite (ACR)** : comme une agence de conduite, il ouvre et ferme à distance les postes
  sources et les interrupteurs IM télécommandés, avec confirmation, alarmes et journal horodaté. Un **réenclencheur**
  tente une refermeture 15 s après un déclenchement sur défaut, puis déclenche définitivement si le défaut
  persiste. Un appareil cadenassé sur place refuse toute manœuvre à distance. Un poste source situé dans un
  chunk non chargé continue d'alimenter le réseau et reste manœuvrable à distance.

## Poste source HTB, secours et gros équipements d'hôpital

- **Poste source HTB 63 kV / 20 kV** grandeur nature : sectionneur 63 kV (ne coupe pas le courant, verrouillé
  tant que le disjoncteur est fermé), disjoncteur 63 kV (déclenche à 120 % pendant 10 s), transformateur
  63 / 20 kV 36 MVA dont la charge de la ville suit l'heure du jeu, régleur en charge (17 prises de 1,5 %,
  l'AUTO tient la consigne à ±1 %), jeu de barres 20 kV avec U, I, P, Q et cos φ, et batterie de condensateurs
  3 × 3 Mvar (l'AUTO tient tan φ ≤ 0,4).
- **Groupe électrogène diesel** 100 / 250 / 500 kVA, secours du transformateur de même numéro : démarre en
  fumant noir, prêt à débiter en 7 s environ, refroidissement à vide de 30 s avant l'arrêt, consommation de
  gazole selon la charge, compteur d'heures. Déclenche sur surcharge (5 s à 120 %), court-circuit, réservoir
  vide ou arrêt d'urgence (Maj + clic droit).
- **Inverseur de sources automatique** I · 0 · II : après 1 s sans Normal, il démarre le groupe et bascule
  les tableaux de son transformateur dessus dès qu'il est prêt, puis revient sur le Normal 10 s après son
  retour stable. Maj + clic droit : essai (coupure simulée) ; MANU pour manœuvrer la poignée soi-même.
- **Onduleur (ASI)** on-line double conversion de 10 à 200 kVA sur un tableau : tient le tableau sur
  batterie, sans coupure, le temps que le groupe démarre (10 min à pleine charge), bipe sur batterie, se
  recharge sur le secteur.
- **Gros équipements d'hôpital** triphasés 400 V, dans la rubrique **ÉQUIPEMENTS HÔPITAL** du catalogue : groupe
  froid à condensation par air 100 kVA, centrale de traitement d'air 25 kVA, IRM 1,5 tesla 80 kVA, scanner 60 kVA,
  stérilisateur à vapeur 45 kVA, four mixte 40 kVA, ascenseur de lits 18 kVA et trois baies informatiques
  (ci-dessous). À la pose,
  chacun est câblé en direct sur le tableau le plus proche et démarre dès que son disjoncteur est fermé (il peut
  aussi marcher sur une sortie d'automate). Il occupe sa vraie emprise, jusqu'à 3 × 2 blocs, et son écran indique
  en marche (kVA, ampères par phase), à l'arrêt ou hors tension.
- **Baies informatiques avec de vrais serveurs** : baie serveurs 8 kVA, baie de stockage 5 kVA (baies de
  disques, robot de sauvegarde) et baie réseau 3 kVA (cœur de réseau, pare-feu, panneaux de brassage),
  chacune avec ses équipements et ses voyants d'activité. Quand le courant arrive, les serveurs démarrent
  pendant 24 s, ventilateurs à fond. Leur charge suit ensuite leur activité : chargés le jour, calmes la nuit
  pendant que le stockage fait ses sauvegardes. Maj + clic droit les arrête proprement en 10 s. Une coupure
  les arrête brutalement : ils vérifient leurs disques au redémarrage suivant (40 s). Mets-les derrière un
  onduleur.
- **Écrans d'état sur les appareils** : le poste source, le secours, les gros équipements et les moteurs
  affichent leur état sur un écran plat fixé sur leur face avant, et non plus sur un texte qui flotte
  au-dessus. Les appareils posés avec une ancienne version reçoivent leur écran quand leur chunk se charge.
- **Des numéros de réseau uniques** : le pack tient un registre des numéros pris (tableaux, automates,
  transformateurs, postes sources) ; un nouvel appareil ne reprend jamais un numéro utilisé par une installation
  dans des chunks non chargés. `/function elec:reg/liste` les affiche ; `/function elec:reg/raz` refait la liste
  à partir des appareils chargés.

## Électricité industrielle

- **Départs moteurs** : un démarreur se câble sur une sortie Q de l'automate, et le moteur sur la même sortie ;
  le démarreur le commande et le protège.
  - **Départ-moteur direct** : disjoncteur-moteur (thermique Ir réglable + magnétique 13 × Ir, manette
    cadenassable) ou contacteur + relais thermique. 6 × In pendant 1 s au démarrage.
  - **Étoile-triangle** : KM1 ligne, KM2 étoile, KM3 triangle et relais thermique. Environ 2 × In en étoile,
    temporisation de 2 à 8 s avant le passage en triangle.
  - **Démarreur progressif** : rampe de 2, 5 ou 10 s limitée à 3 × In, puis contacteur de by-pass.
  - **Variateur de vitesse** : 10 à 60 Hz, rampes de 1 à 10 s, pas d'appel de courant, vitesse et courant
    affichés sur son écran.
  - Contacts de marche (13-14) et de défaut (97-98) à câbler sur des entrées de l'automate.
- **Sans automate** : dans le schéma, branche une lampe, un radiateur, un moteur, un convoyeur ou un démarreur
  sur un coffret (ou bouton **⚡ Direct** du tournevis) : il fonctionne dès que le disjoncteur du coffret est
  fermé.
  Posé loin de tout automate, un appareil est câblé en direct d'office.
- **Rotor bloqué** : un bloc devant l'arbre du moteur et il absorbe 6 × In. Un relais thermique réglé à In
  le coupe en quelques secondes ; Ir réglé trop haut, le bobinage grille au bout de 15 s.
- **Armoire de distribution** : disjoncteur de tête Q0 et quatre départs D1 à D4, chacun avec son calibre
  (2 à 63 A), sa courbe (B, C ou D) et son étiquette (éclairage, prises, moteurs, chauffage…). Au tournevis,
  chaque appareil choisit son départ. Une surcharge ne coupe que son départ : c'est la sélectivité.
  L'écran de l'armoire et la pince donnent le courant de chaque départ.

## Bruitages

Tous les appareils et tous les outils ont leurs sons, synthétisés pour le pack et sous-titrés en français et
en anglais : claquement des disjoncteurs et des contacteurs, ronflement des transformateurs, moteur qui
démarre et tourne selon sa vitesse, moteur bloqué qui grogne, sifflement du variateur, buzz du démarreur
progressif, alarme du contrôleur d'isolement, arc électrique, et bien d'autres.

## Le matériel

<img src="docs/fr/gallery.png" alt="Tous les appareils et outils du pack, rendus à partir des modèles 3D">

Chaque appareil est un vrai modèle 3D du resource pack, avec ses pièces animées : boutons qui s'enfoncent,
levier du disjoncteur, voyants et luminaire qui s'allument, accouplement du moteur qui tourne, convoyeur
qui transporte les entités. Les modules d'entrée et de sortie redstone relient l'automate aux portes, pistons
et lampes vanilla.

## Sécurité et consignation

| Tension | Appareils | Risque |
|---|---|---|
| **TBTS 24 V** | boutons, capteurs, voyants, modules | aucun |
| **BT 230 / 400 V** | automate, luminaire, moteur, convoyeur, coffret, armoire, démarreurs | électrisation au démontage sous tension, le différentiel déclenche |
| **HTA 20 kV / HTB 63 kV** | transformateur, poste source | arc électrique, les gants BT ne protègent pas |

**Consigner avant d'intervenir**, comme sur un chantier : mettre le disjoncteur sur O, poser le cadenas,
vérifier l'absence de tension à la VAT, puis démonter. En HTA / HTB : ouvrir l'appareil, cadenas, VAT HT.

---

## Installation

1. Télécharge les deux zips : [datapack](https://github.com/NycolazSec/electrician-datapack/raw/main/dist/ElectricienRealiste_DP.zip) et [resource pack](https://github.com/NycolazSec/electrician-datapack/raw/main/dist/ElectricienRealiste_RP.zip) (dossier [`dist/`](dist)).
2. `ElectricienRealiste_DP.zip` va dans `saves/<ton monde>/datapacks/` (ou `world/datapacks/` sur un serveur),
   puis `/reload`.
3. `ElectricienRealiste_RP.zip` est le resource pack : il est **indispensable**, car il contient les modèles 3D
   et la police du logiciel.
4. En jeu : `/function elec:kit` pour recevoir le kit, ou **Échap → ⚡ Électricien Réaliste → Catalogue**
   en mode Créatif.

### Langue

La langue vaut pour tout le serveur, car les écrans et les étiquettes des appareils sont partagés par tous
les joueurs. Les opérateurs la changent avec :

```mcfunction
/function elec:lang/fr
/function elec:lang/en
```

ou depuis **Échap → ⚡ Électricien Réaliste → Français / English**. Un nouveau monde démarre en anglais ;
un monde qui avait déjà le pack reste en français. Les appareils déjà posés changent de langue aussi, mais
les objets déjà dans les inventaires gardent le nom qu'ils avaient en étant donnés.

### Sur un serveur

Le resource pack peut être envoyé automatiquement aux joueurs. Dans `server.properties` :

```properties
resource-pack=https://raw.githubusercontent.com/NycolazSec/electrician-datapack/main/dist/ElectricienRealiste_RP.zip
resource-pack-sha1=e637f971ba3ef602896c76e78024da6abb2ad969
require-resource-pack=true
```

Le SHA-1 correspond au resource pack actuel de `dist/` ; `./build.sh` l'affiche à chaque génération.
Les joueurs sans droits d'opérateur peuvent tout utiliser : les fenêtres passent par `/trigger`.

## Mise en service rapide

1. Pose le **coffret** sur un mur, puis l'**automate** : le schéma de l'installation s'ouvre, clique le
   bouton **⚡** du coffret qui alimente l'automate (ou ferme le schéma pour garder le branchement proposé).
2. Pose un bouton vert, un bouton rouge, des voyants : le schéma s'ouvre, clique **⚡** sur l'automate puis la
   borne (I1 à I16 ou Q1 à Q16). Plus rapide : clic droit sur l'automate avec l'outil Schéma, puis **+** sur
   chaque appareil (première borne libre). Pour recâbler plus tard : outil Schéma, puis **⚡ Brancher**.
3. Clic droit sur le coffret pour mettre le disjoncteur sur I : l'automate s'allume.
4. Pose le **PC** et fais un clic droit dessus : le logiciel AutoLadder s'ouvre. Charge un exemple ou dessine
   ton programme, transfère-le dans l'API, puis passe en RUN.
5. Pour un moteur : pose un démarreur, câble-le sur une sortie Q, câble le moteur sur la même sortie, et règle
   Ir sur 3,3 A au tournevis (le départ-moteur direct se ferme ensuite d'un clic droit).
6. Pour le réseau complet, pose dans l'ordre le poste source, le transformateur, puis les coffrets :
   chaque appareil se relie à l'appareil amont le plus proche. Avec l'outil Schéma, tu peux changer ce
   lien ; au tournevis, le calibre du coffret et la puissance du transformateur. Un coffret sans transformateur à moins
   de 64 blocs est alimenté en direct.

Clic gauche sur un appareil pour le démonter : l'objet est rendu.

## Construire depuis les sources

Tout le pack est généré par des scripts Python, des fonctions aux textures :

```bash
pip install pillow numpy
./build.sh            # génère build/, puis dist/*.zip, et affiche le SHA-1 du resource pack
./build.sh --check    # + vérifie chaque commande contre les arbres Brigadier officiels de la 26.3 et de la 26.4,
                      #   et simule le moteur ladder, les protections et le schéma, en français et en anglais
./build.sh --docs     # + régénère les images des README (docs/en, docs/fr)
```

| Fichier | Rôle |
|---|---|
| `src/geom.py` | types d'appareils, modèles 3D, pièces animées |
| `src/gen_dp.py` | générateur du datapack : moteur ladder, appareils, outils |
| `src/ui_zelio.py`, `src/ui_canvas.py` | logiciel AutoLadder : palettes, schéma dessiné |
| `src/grid.py`, `src/prot.py` | réseau HTB / HTA / BT triphasé, protections, court-circuits, régimes de neutre |
| `src/indus.py` | départs moteurs, variateur, démarreurs, armoire de distribution |
| `src/sfx.py`, `src/gen_sounds.py` | bruitages : liste des sons, synthèse des fichiers OGG |
| `src/lang.py`, `src/i18n.py`, `src/lang_en.py` | choix de la langue, version anglaise du datapack, traductions |
| `src/glyphs.py` | police graphique du logiciel (symboles ladder, icônes) |
| `src/gen_rp.py` | resource pack : modèles et textures |
| `src/validate.py` | validation hors ligne des commandes (données [misode/mcmeta](https://github.com/misode/mcmeta)) |
| `src/td.py` | TGBT → coffrets divisionnaires, sélectivité |
| `src/sch.py` | schéma de l'installation : vue pieuvre, vue complète, branchement, bornes, noms |
| `src/sim.py`, `src/sim_grid.py`, `src/sim_sch.py` | mini-interpréteur mcfunction : tests du ladder, des protections et du schéma |
| `src/presentation.py` | images du README, rendues à partir des modèles |

Les textes du jeu sont écrits en français dans les générateurs et traduits dans `src/lang_en.py`.
Les zips sont reproductibles : les mêmes sources donnent toujours le même SHA-1.

## Compatibilité

- Minecraft Java **26.3** et **26.4** (formats de data pack 121 à 129, de resource pack 97.1 à 104)
- Vanilla (solo et serveur), Paper, Purpur
