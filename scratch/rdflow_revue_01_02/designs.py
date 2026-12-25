"""One mechanic-driven review for each of 60 entries. Family icons stay shared."""
# Canonical generator => (single readable emblem, optional small related motif).
# The same entry is used for all members that already share its generator.
ICONS={
1:('One pale cyan line divides into two, then each branch divides again into four visible ends. It is a clean mathematical branching cascade, not a tree or a snowflake.','One small cyan branching fork divides once into two ends.'),
2:('A single broad golden sand pile with a small avalanche sliding down its right slope. Its triangular heap and falling sand remain distinct.','One small golden falling sand grain with a short downhill trail.'),
3:('One enormous gray stone hand closes around a small dark target. The thick thumb and three squared fingers visibly grip the target.','One small thick gray stone fist seen from the side.'),
4:('One dense poisonous green vapor cloud with an uneven outer edge surrounds a single dark target silhouette. The vapor is not a shield or a leaf.','One small bright green poison droplet with a dark outline.'),
5:('One vivid green toxic burst expands outward from a compact center, with three wide unequal cloudy lobes. It is a spreading plague, not a flower.','One small open green spore puff with three unequal lobes.'),
6:('One dark eclipse disc covers most of a large warm-gold sun. A thin exposed golden crescent remains clearly visible around the dark disc.','One small black eclipse disc partly covers a gold sun.'),
7:('One jagged purple crack splits a dark ground slab from top left to bottom right. The two sides of the ground are visibly separated.','One small violet fissure has two uneven branching ends.'),
8:('One dark violet portal opening stands upright; a thick pale arrow enters it on one side and leaves from the other. No door, eye or shield.','One small dark violet portal has a pale square-stepped rim.'),
9:('Two thick dark metal chain links are connected; the lower link is split by one violet fracture. It is a breaking chain, not a bracelet.','One small broken dark chain link with a violet split.'),
10:('One broad ochre sand dune rises into a single rightward sand gust. The dune and moving sand remain recognizable as sand, not fire.','One small ochre sand curl has a pale windward edge.'),
11:('One broad cyan cyclone funnel narrows downward, with one short dark silhouette being drawn toward its center. It is wind, not water.','One small pale cyan wind spiral has an open center.'),
12:('Two thick thorny green roots close like jaws around one small dark target. Their curved thorn tips visibly point inward.','One small green hooked thorn curls inward.'),
13:('One sacred young green tree grows upward while two thick brown roots grip one small dark target at its base. The tree and held target remain recognizable.','One small amber sap droplet contains a bright green leaf.'),
14:('One broad dark-green banyan canopy stands above three long hanging roots. It is a mature tree with aerial roots, not a damaging explosion.','One small green banyan leaf has a short hanging root.'),
15:('One complete straight upright Minecraft sword with a broad silver blade, a blocky dark crossguard and a sturdy brown grip. The tip and pommel are both visible.','One small silver sword blade tip with a thick dark outline.'),
22:('One complete broad silver Minecraft sword points toward a much larger dark monster head. Their size difference and the sword point are unmistakable.','One small dark giant head has two pale square eyes.'),
25:('One complete broad silver Minecraft sword points upward beside one long cyan speed streak. Sword and streak remain clearly separated.','One small cyan speed streak with a tapered square-stepped tail.'),
26:('One complete thick silver Minecraft sword points right; one long pale reach line continues far past its tip. The line means reach, not an arrow projectile.','One small pale horizontal reach line ends in a short outward mark.'),
27:('One broad dark cursed Minecraft sword stands beside one mostly broken red heart. The sword and heart are separate; there is no healing cross.','One small dark-red broken heart has a visible gap.'),
28:('One complete silver Minecraft sword has a clearly chipped blade edge; a large orange upward power mark sits beside the damaged edge.','One small chipped silver blade fragment has a bright orange upward mark.'),
29:('One complete pristine silver Minecraft sword has an intact bright edge; a single gold glint touches the blade near its tip. It is not cracked or rusty.','One small intact bright sword edge carries a gold glint.'),
30:('One complete broad silver Minecraft sword crosses three separate successive white slash marks. The three marks are clearly distinct from the blade.','Three short parallel white slash marks increase in length.'),
31:('One broad silver Minecraft sword draws a red life droplet toward a separate red heart. A thick curved red return arrow points from blade to heart, not away.','One small red heart receives a red droplet from the right.'),
34:('One red heart with a missing section sends a thick crimson droplet toward a broad silver sword. The direction is from health into the weapon, not healing.','One small red heart has a dark missing segment and an outward droplet.'),
35:('One open pale hand offers a large red heart to a separate simple living target on the right. A short pale arrow points from the hand to that target; no attack wound.','One small red heart moves right with a short pale arrow.'),
36:('One broad silver Minecraft sword carries a bright green poison droplet near its tip. Keep the sword and green droplet clearly distinct.','One small red heart has a pale healing glint, separate from the poison droplet.'),
37:('One complete charcoal Minecraft sword has a large withered dark skull on the blade. Its broad blade, squared guard and grip remain recognizable.','One small charcoal wither skull has two pale empty eye sockets.'),
39:('One complete broad silver Minecraft sword strikes one large golden critical-hit spark above a flat ground line. Sword, spark and ground are distinct.','One small four-point gold critical spark with thick square-stepped points.'),
41:('One complete broad Minecraft sword points straight down, its silver tip striking a single orange impact on the ground. The brown grip is above the blade.','One small downward white motion mark terminates at a gold impact.'),
44:('One complete broad silver Minecraft sword crosses one wide pale sweeping arc extending to the right. The solid sword and the arc are separate.','One small pale curved sweep opens toward the right.'),
47:('One complete broad silver Minecraft sword crosses one orange sweeping flame arc. The sword and the fire arc are separate, and the sword is not burning by itself.','One small orange flame tongue follows a curved amber sweep.'),
49:('One complete thick Minecraft sword crosses a broad red-orange circular burning slash. One blue downward slowing mark sits outside the arc.','One small orange flame touches a short blue downward mark.'),
50:('One intact broad gray Minecraft pickaxe crosses a closed gold padlock. Both the complete tool and the locked shackle are obvious and unbroken.','One small closed gold padlock has a thick unbroken shackle.'),
51:('One brown inventory bag is tied by a short silver chain to one pale cyan soul flame. The bag, chain and flame are all distinct.','One small cyan soul flame has a dark center and two uneven tips.'),
52:('One broad silver sword points at the head of a dark wounded creature. A small half-empty red health bar sits below the creature, not a dropped skull.','One small red health bar is half empty.'),
53:('One large pale Minecraft skeleton skull is shown alone, with two dark square eye sockets and a broad squared jaw. It is a dropped head, not armor.','One small pale square skull has two dark eye sockets.'),
54:('One heavy silver guillotine blade hangs point-down in a dark wooden frame. A small nearly empty red health mark sits underneath, separate from the blade.','One small red heart has only a single bright segment left.'),
55:('Three separate steel-helmeted allied soldiers stand together beneath one gold command banner. The three helmets must remain distinct.','One small gold command banner has a dark squared pole.'),
57:('One broad silver sword stands beside one dark-blue crescent moon. A single pale glint on the blade suggests an attack from darkness.','One small dark-blue crescent moon has a pale inner edge.'),
58:('One large bright green emerald sits beside a small dark illager mask with a square nose. The emerald is the reward, not a poison drop.','One small faceted emerald has a bright flat center.'),
59:('One pale healing cross is interrupted by a thick dark red wound slash. The broken cross and slash remain clearly separated and recognizable.','One small broken pale healing cross carries a dark red cut.'),
60:('One broken dark sword stands beside one broad blue downward movement arrow. They indicate weakness and slowness, not healing.','One small blue downward arrow has a thick stepped tip.'),
}
# For each index: selected book color, ribbon, and individualized rationale.
def read_rows(text):
 d={}
 for line in text.strip().splitlines():
  i,cover,band,reason=(x.strip() for x in line.split('|',3));i=int(i);assert i not in d
  d[i]={'cover':cover,'band':band,'reason':reason}
 return d
REVIEW=read_rows('''
1|#2D486B|#B9EFF2|Le doublement est une bifurcation mathématique, pas un arbre ; cyan des ramifications.
2|#80551F|#F5D382|La masse critique est un tas de sable qui s’effondre ; couverture sable au lieu de gris.
3|#5A5049|#E1B495|La main de titan serre une cible ; pierre et cuivre, sans la confondre avec un bouclier.
4|#275C2A|#C7ED89|Le miasme colle à sa cible ; vert toxique et nuage, pas simple goutte curative.
5|#315B21|#D3EE8C|La peste se propage en explosion autour de la cible ; burst vert distinct du voile collant.
6|#302354|#F6D17B|L’éclipse masque le soleil et aveugle ; disque sombre et couronne solaire or.
7|#42236C|#DEB9F4|La faille du néant déchire le sol ; violet sombre et fissure, pas un portail.
8|#333475|#C3C1FF|La porte avale puis rejette : ouverture et sens entrée-sortie, distincts de la faille.
9|#3D304A|#CEB1E2|Une chaîne se rompt dans le vide ; maillon brisé violet, pas symbole de lien intact.
10|#865A28|#F5D59B|Mur de sable et cécité : dune ocre et rafale de sable, pas une flamme.
11|#146777|#B4F2EF|Un cyclone de vent attire la cible ; turquoise aérien au lieu d’eau ou feu.
12|#295A30|#BCE39B|Des racines épineuses saisissent : mâchoire végétale autour d’une cible.
13|#2D6539|#F4D274|L’arbre sacré pousse avec la sève ; vert feuillage et ambre, pas arbre générique mort.
14|#345532|#C1DE9D|Banyan et racines d’intimidation sans dégâts ; grande canopée, aucune explosion.
15|#465460|#DDE8E9|Tranchant de base : épée métallique commune avec nuances acier.
16|#3D5474|#C7D9EF|Tranchant renforcé : même épée que la famille, bleu acier plus soutenu.
17|#235B6F|#BCEAF0|Tranchant contre armure : même épée, accent cyan métallique et éclat coupant.
18|#294A85|#BED8FB|Tranchant avancé : même épée, bleu avancé et boucle argent conservée.
19|#532D7A|#DDC5FA|Tranchant ultra : même épée, violet de progression sans changer son sprite.
20|#822A36|#F4B5B4|Tranchant extrême : même épée, rouge rubis et boucle existante.
21|#513278|#F5D46A|Tranchant suprême : même épée familiale, son traitement doré est conservé ; violet royal et or.
22|#50616D|#D9E3DF|Lame prometteuse contre créature robuste : épée et tête de grande cible, base familiale.
23|#74543C|#EACCAC|Tueur de géants : même cible et épée que la famille, terre et acier plus intenses.
24|#47396E|#D5BEEB|Tueur de titans ou boss : même base de famille, violet et onde d’impact.
25|#1F647B|#B8EFF2|Frappe rapide : épée et sillage cyan de vitesse, pas projectile.
26|#3E3975|#CCC9FA|Allonge d’attaque et de minage, sans dégâts en plus : épée et ligne de portée.
27|#502640|#F1A9B5|Épée maudite à dégâts élevés mais fatale au porteur : lame sombre et cœur brisé, sans croix de soin.
28|#764C31|#F1C592|Puissance liée à l’usure : lame ébréchée et hausse, contraire de Keen Edge.
29|#34516B|#D9F1F4|Puissance liée à la durabilité restante : épée intacte et éclat, pas lame usée.
30|#633873|#EDCBF3|Coups consécutifs : trois marques de taille croissante près de la même épée.
31|#6F2033|#F4B0B1|Vol de vie : flux de la lame vers le cœur du porteur, base commune de famille.
32|#8A2933|#F7B5A8|Vol de vie renforcé et vitesse : même base que Bloodthirst, rouge plus vif.
33|#572346|#F0BECD|Drain et absorption excédentaire : même lame-cœur familiale avec teinte vin.
34|#782A39|#F2B4AC|Le pacte dépense la vie pour infliger des dégâts : cœur incomplet vers l’épée, sens opposé au vol de vie.
35|#9B3A50|#F9D4CB|La transfusion soigne la cible touchée et annule les dégâts : main qui donne le cœur, pas drainage personnel.
36|#375E2D|#F1B3AE|Soin au porteur et poison sur la cible : lame à goutte verte et petit cœur séparé.
37|#37383F|#D1C4DF|Applique Wither : lame charbon et crâne flétri, base partagée avec Wither Blade.
38|#49345C|#D6C4EE|Bonus contre cible déjà flétrie : même lame et crâne de famille, violet plus marqué.
39|#4C5C6D|#F4DC93|Critique possible au sol : épée et éclat doré, base familiale avec Crit Rate.
40|#70502D|#F6D77F|Chance critique supérieure : même épée-éclat familiale et boucle rubis conservée.
41|#345D73|#C9E9F2|Attaque en chute : épée pointée vers le bas, pas flèche projectile.
42|#265E7C|#C8F2F4|Frappe plongeante et onde : même épée descendante de famille, bleu plus intense.
43|#864523|#FFD29D|Impact météorique : même épée plongeante, orange d’impact et traînée de feu.
44|#455D6C|#D9EAF0|Dégâts de balayage augmentés : épée et arc clair, base commune.
45|#2F646C|#C0EDE8|Balayage chargé renforcé : même épée et arc de famille, turquoise acier.
46|#503A72|#E2C9F1|Onde de balayage annihilante : même épée-arc familiale avec énergie violette.
47|#80451F|#F9C996|Balayage de feu chargé : épée et arc enflammé, base commune des deux paliers.
48|#A33119|#FFCA91|Balayage embrasé prolongé : même épée et flamme de famille, orange plus vif.
49|#842D22|#F5B394|Entaille circulaire qui brûle et ralentit : cercle de feu avec petit signe bleu de lenteur.
50|#455C6D|#F2D576|Objet indestructible : outil complet et cadenas intact, plutôt qu’un bouclier de protection.
51|#423675|#BDEBEA|Objet conservé à la mort : sac d’inventaire lié à une âme cyan.
52|#65373E|#E9BCB0|Bonus sur cible blessée et gains après élimination : épée à la tête d’une cible blessée, sans crâne de butin fictif.
53|#534C46|#E4D8BC|Chance de recevoir la tête : crâne seul comme butin, pas casque protecteur.
54|#6D3336|#EAC1AC|Exécution sur cible presque morte : lame de guillotine et vie basse.
55|#4D5B55|#EBD17B|Invoquer une patrouille alliée : trois casques sous une bannière, base de famille.
56|#4B3C72|#E9CD7B|Invoquer la légion renforcée : mêmes soldats et bannière, violet de rang supérieur.
57|#2D305C|#BEC4E7|Dégâts accrus dans l’ombre : lune sombre et lame, pas soleil ni soin.
58|#23573D|#B8EEAC|Butin d’émeraudes sur les villageois et illageois : cristal et masque d’illageois.
59|#733C48|#EBC6BD|Faiblesse et soins reçus réduits : une croix de soin cassée, pas un bonus de soin.
60|#4A456E|#C3D5EE|Faiblesse et lenteur : lame brisée et flèche descendante bleue, pas croix médicale.
''')
assert set(REVIEW)==set(range(1,61))
# Active aura generators only; shape is an elemental energy field, not an extra emblem.
# (theme palette, individual flow and anatomy)
AURA={
4:(['#3DAA35','#9FEA65','#D9F9B2'],'A thin toxic-green vapor hugs the lower left of the empty book silhouette and climbs as two wispy unequal curls. Keep open holes inside the vapor and only a few faint yellow-green motes.'),
5:(['#529A21','#A9E65B','#E1F7A8'],'A plague pulse pushes three uneven, translucent spore-laden wisps outward from below the book: a long fork to the right, a short upper-left wisp, and a low broken wake.'),
6:(['#5B3CA8','#C6A4EB','#FFE080'],'A dark violet eclipse corona surrounds only the upper left of the book, edged by narrow gold light; two isolated faint rays leak outward from the uncovered side.'),
7:(['#5D2DA2','#AC72E5','#EED6FF'],'A slender violet void tear climbs diagonally behind the book. Its two irregular edges pull inward, with a few dim square fragments near the split; no swirling liquid.'),
8:(['#4B47B7','#929EF1','#E1E1FF'],'Two thin horizontal blue-violet dimensional light planes open at different heights, bend toward a dark gap, and fade into the upper right. Keep their paths apart.'),
10:(['#BA8439','#EBC97B','#FFF0B5'],'Fine ochre sand streams sweep left to right low behind the book, gathering into one high curled dune crest at the right; sparse grains taper away downwind.'),
11:(['#168DA0','#7CDDE1','#E0FFFF'],'A broad airy cyan cyclone curves upward around an open center, built from several fine discontinuous wind filaments. A narrow lower tendril draws inward and fades.'),
13:(['#68A948','#C7E885','#FFF0AA'],'Living green sap light grows from lower left into delicate branching leaf-shaped wisps; three thin warm divine rays descend from above the tree-like flow without a solid crown.'),
14:(['#388252','#8ACF83','#DBF1B9'],'Deep green root-energy threads rise from below and divide into a loose asymmetric leaf canopy high on one side. Several softly fading leaf motes drift downward on the opposite side.'),
17:(['#37A8B3','#A9EFF1','#F0FFFF'],'A single precise icy-cyan cutting gleam rises diagonally beside the book, with two very short reflected glints. It is thin blade light, not smoke or a rigid rectangular strip.'),
19:(['#7950C9','#C5A9FA','#EFE4FF'],'Three fine violet prismatic sword-light rays diverge upwards from one low origin, each a different length, with translucent edges and wide empty spaces.'),
21:(['#D6A72A','#FFE47A','#FFF9D3'],'Radiant gold divine light rises from behind the book: one tall narrow central ray and four shorter asymmetrically spaced rays, with a warm translucent glow beneath. No solid crown or halo.'),
24:(['#BD7541','#F2B175','#FFE0AE'],'A heavy orange impact pulse spreads sideways close to the bottom, with one rising dust wisp and a few faint ember-like fragments. No red healing marks.'),
31:(['#A62B49','#E97A80','#FFD5C9'],'A fine crimson life-current curls inward toward the book from the upper left, then fades into a warm soft pulse. It is energy flowing in, not liquid dripping.'),
32:(['#BE354A','#F58D82','#FFE0C5'],'Two energetic red life wisps stream toward the book from the right, accompanied by a thin pale speed trail. Keep them feathered and open, never a broad solid band.'),
33:(['#96345E','#E79AAE','#F8D789'],'A wine-red life-current converges gently from the sides into a small warm gold absorption glow below. Use thin separated currents, no waterfall and no liquid drops.'),
34:(['#A93B4E','#EF9892','#FFE0AA'],'A crimson filament leaves the book toward upper right and gradually turns into a short gold power flare; the energy travels out rather than into a heart.'),
35:(['#75BD81','#C6F0B5','#FFF4D9'],'A soft pale green healing glow flows outward from the book toward the right in two thin distinct streams, with a few warm pink motes. Do not draw a medical cross in the aura.'),
36:(['#4C9C3D','#B1E99A','#F5D0BE'],'A slim red life-current curls inward at the lower left while a separate green poison mist moves outward at the upper right. Keep a transparent gap between the two effects.'),
37:(['#5E5B65','#ABA6AE','#DFD5DF'],'Dry charcoal-violet wither wisps curl away as brittle fading smoke at the upper right, breaking into a few dark ash specks. No fluid drips or green healing glow.'),
39:(['#BD9550','#F9DB83','#FFF7CD'],'One concentrated pale-gold critical flash sends one long narrow ray upward and two short unequal rays sideways; their luminous tapered ends fade without a solid star-shaped blob.'),
43:(['#C65B25','#FAAD5E','#FFE4AE'],'A thin orange meteor wake descends from the upper left and ends in two low, outward ground-level impact wisps. Small hot specks fade away from the landing point.'),
46:(['#7650AE','#BE9BE8','#F2E2FF'],'A wide but fine violet cutting wave sweeps from lower left to upper right, with one short trailing return filament. Keep the wave open and pointed, not a full opaque ring.'),
48:(['#C74D1C','#FF9B3C','#FFE3A1'],'An orange sweeping flame flows rightward in three connected but slender tongues, with short ember trails that fade independently. It is fire, never a solid rectangular band.'),
49:(['#AF3B23','#F48746','#D7DAF1'],'A low red-orange circular slash stays open at the top, carrying short flickering flame tongues; a faint detached cool-blue slowing wisp stays outside the slash.'),
52:(['#A7724A','#EDC291','#FFF0D7'],'A fine descending steel-white strike gleam ends in a compact warm-gold impact sparkle below. No medical cross, skull shower, or floating armor.'),
57:(['#444179','#8489B7','#D8DEF0'],'A translucent midnight-violet hunting wisp slips horizontally from the right beneath a faint cool moonlit edge; two dim broken shadow tendrils fade behind it.'),
}
assert len(AURA)==27
AURA_FR={
4:'Vapeur toxique verte, deux volutes ouvertes qui montent ; pas de masse opaque.',
5:'Trois nappes de spores vertes qui s’écartent du centre, distinctes du voile de Miasma.',
6:'Couronne d’éclipse violette incomplète et deux rayons d’or du soleil masqué.',
7:'Déchirure de néant violette fine et fragments attirés vers la fissure.',
8:'Deux plans de lumière bleu-violet séparés, pliés vers une ouverture dimensionnelle.',
10:'Filets de sable ocre portés par le vent, avec une crête unique à droite.',
11:'Filaments cyan d’un cyclone ouvert et courant inférieur dirigé vers son centre.',
13:'Sève verte ascendante, feuilles lumineuses et rayons sacrés dorés fins.',
14:'Racines de lumière verte et feuillage aérien asymétrique, sans onde de dégâts.',
17:'Fin éclat coupant cyan-acier, avec deux reflets séparés.',
19:'Trois rayons prismatiques violets divergents, pas des barres pleines.',
21:'Rayons divins dorés d’intensités différentes et lueur sous-jacente transparente.',
24:'Onde de choc chaude au sol et poussière d’impact, pas de soin.',
31:'Courant de vie rouge fin rentrant vers le livre ; aucune goutte de colle.',
32:'Deux filets rouges convergents accompagnés d’un sillage de vitesse.',
33:'Courants de vie couleur vin convergeant vers une lueur d’absorption dorée, sans cascade.',
34:'Filament rouge sortant qui devient éclat de puissance doré : sacrifice, pas soin.',
35:'Lueur de soin verte dirigée vers l’extérieur, sans croix opaque dans l’aura.',
36:'Courant de soin rouge entrant et brume de poison verte sortante, séparés.',
37:'Fumées sèches charbon-violet de Wither et rares cendres, sans liquide.',
39:'Flash critique doré à rayon principal et rayons latéraux courts.',
43:'Traînée météorique descendante orange et deux souffles d’impact au sol.',
46:'Onde de coupe violette fine et ouverte, accompagnée d’un filament de retour.',
48:'Trois langues de feu orange effilées suivant le balayage, avec braises atténuées.',
49:'Entaille circulaire de feu ouverte avec une brume bleue distincte de ralentissement.',
52:'Éclat descendant acier et petit impact doré, sans croix de soin.',
57:'Voile de chasse nocturne violet translucide, avec fin liseré lunaire.',
}
assert set(AURA_FR)==set(AURA)
