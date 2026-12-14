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
dessiné et cliquable, et tu alimentes le tout par un réseau HTB / HTA / BT avec ses transformateurs.
Les protections réagissent comme en vrai : surcharge, court-circuit, défaut d'isolement. Pour intervenir
en sécurité, il faut consigner.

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

## Le réseau électrique

<img src="docs/fr/grid.png" alt="Chaîne poste source, transformateur, coffret BT et récepteurs, avec les protections de chaque étage">

- **Poste source** HTB / HTA 63 kV → 20 kV, avec interrupteur HTA.
- **Transformateur** HTA / BT 20 kV → 400 V, de 25 à 2500 kVA, avec fusibles HTA et disjoncteur BT général.
  Trop chargé, il chauffe puis déclenche et coupe tout l'aval.
- **Coffret BT modulaire** : module disjoncteur sur rail DIN de 10 à 125 A, courbe B, C ou D (magnétique à 5, 10
  ou 20 In), pouvoir de coupure de 3 à 25 kA, et module différentiel 30 mA, 300 mA ou sans
  (Maj + clic droit pour le tester). Déclenchement thermique en cas de surcharge, magnétique et instantané en
  cas de court-circuit.
- **TGBT** : disjoncteur de puissance en boîtier moulé de 100 à 630 A, réglage long retard Ir de 0,7 à 1 In,
  pouvoir de coupure Icu de 25 à 100 kA, bloc Vigi en option.
- **Courant de court-circuit et pouvoir de coupure** : chaque tableau calcule son Icc présumé à partir de la
  puissance du transformateur et de la longueur du câble, et l'affiche sur son écran. Si l'Icc dépasse l'Icu du
  disjoncteur, il explose et c'est l'amont qui coupe ; entre Ics et Icu, il coupe mais doit être remplacé.
- **Régimes de neutre** réglés sur le transformateur (le réseau public est en TT) :
  TT (seul le différentiel élimine un défaut d'isolement), TN-S (le défaut est un court-circuit éliminé par le
  magnétique si le câble n'est pas trop long), TN-C (PEN, différentiel inopérant, interdit sous 10 mm²) et IT
  (le **contrôleur permanent d'isolement** sonne au premier défaut, le second défaut déclenche).
- **Vraies charges en watts** : luminaire 80 W, convoyeur 750 W, moteur 1,5 kW avec courant d'appel au démarrage,
  radiateur 2 kW, borne de recharge VE 7,4 kW.
- **Défauts** : de l'eau sur un appareil sous tension provoque un court-circuit ; démonter un appareil HTA / HTB
  sans consigner provoque un arc électrique.
- La **pince ampèremétrique** affiche le courant, le calibre et la charge du transformateur.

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
| **BT 230 / 400 V** | automate, luminaire, moteur, convoyeur, coffret | électrisation au démontage sous tension, le différentiel déclenche |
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
resource-pack-sha1=384313fd7de9ca3429c5d53b07c3a3e79237c03e
require-resource-pack=true
```

Le SHA-1 correspond au resource pack actuel de `dist/` ; `./build.sh` l'affiche à chaque génération.
Les joueurs sans droits d'opérateur peuvent tout utiliser : les fenêtres passent par `/trigger`.

## Mise en service rapide

1. Pose le **coffret** sur un mur, puis l'**automate** : il prend le n°1.
2. Pose un bouton vert, un bouton rouge, des voyants : une palette de câblage s'ouvre, clique sur la borne
   (I1 à I8 ou Q1 à Q8). Pour recâbler plus tard : clic droit avec le tournevis.
3. Clic droit sur le coffret pour mettre le disjoncteur sur I : l'automate s'allume.
4. Pose le **PC** et fais un clic droit dessus : le logiciel AutoLadder s'ouvre. Charge un exemple ou dessine
   ton programme, transfère-le dans l'API, puis passe en RUN.
5. Pour le réseau complet, pose dans l'ordre le poste source, le transformateur, puis les coffrets :
   chaque appareil se relie à l'appareil amont le plus proche. Au tournevis, tu peux changer ce lien,
   le calibre du coffret et la puissance du transformateur. Un coffret sans transformateur à moins
   de 64 blocs est alimenté en direct.

Clic gauche sur un appareil pour le démonter : l'objet est rendu.

## Construire depuis les sources

Tout le pack est généré par des scripts Python, des fonctions aux textures :

```bash
pip install pillow numpy
./build.sh            # génère build/, puis dist/*.zip, et affiche le SHA-1 du resource pack
./build.sh --check    # + vérifie chaque commande contre les arbres Brigadier officiels de la 26.3 et de la 26.4,
                      #   et simule le moteur ladder et les protections, en français et en anglais
./build.sh --docs     # + régénère les images des README (docs/en, docs/fr)
```

| Fichier | Rôle |
|---|---|
| `src/geom.py` | types d'appareils, modèles 3D, pièces animées |
| `src/gen_dp.py` | générateur du datapack : moteur ladder, appareils, outils |
| `src/ui_zelio.py`, `src/ui_canvas.py` | logiciel AutoLadder : palettes, schéma dessiné |
| `src/grid.py` | réseau HTB / HTA / BT, protections, court-circuits |
| `src/lang.py`, `src/i18n.py`, `src/lang_en.py` | choix de la langue, version anglaise du datapack, traductions |
| `src/glyphs.py` | police graphique du logiciel (symboles ladder, icônes) |
| `src/gen_rp.py` | resource pack : modèles et textures |
| `src/validate.py` | validation hors ligne des commandes (données [misode/mcmeta](https://github.com/misode/mcmeta)) |
| `src/sim.py`, `src/sim_grid.py` | mini-interpréteur mcfunction : tests du ladder et des protections |
| `src/presentation.py` | images du README, rendues à partir des modèles |

Les textes du jeu sont écrits en français dans les générateurs et traduits dans `src/lang_en.py`.
Les zips sont reproductibles : les mêmes sources donnent toujours le même SHA-1.

## Compatibilité

- Minecraft Java **26.3** et **26.4** (formats de data pack 121 à 129, de resource pack 97.1 à 104)
- Vanilla (solo et serveur), Paper, Purpur
