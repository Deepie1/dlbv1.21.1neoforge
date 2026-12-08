#  Deep Lucky Block -- MISE A JOUR DU WORKSPACE MCREATOR
#
#  CE FICHIER EST EN ASCII PUR, ET IL DOIT LE RESTER.
#     Windows PowerShell 5.1 lit un .ps1 SANS BOM comme de l'ANSI
#     (page de codes 1252), pas comme de l'UTF-8. Un tiret cadratin
#     U+2014 y est code E2 80 94 ; relu en 1252 cela donne trois
#     caracteres, dont 0x94 = guillemet fermant courbe. Or PowerShell
#     accepte les guillemets courbes comme DELIMITEURS DE CHAINE : le
#     tiret refermait donc la chaine en plein milieu, et tout le reste
#     du fichier devenait incomprehensible. Le script a ete livre une
#     premiere fois avec un tel tiret ligne 251 et a refuse de
#     s'analyser, en signalant des erreurs trente lignes plus loin.
#     Le collage dans la console marchait, lui, parce que le texte y
#     arrive deja decode : seule la lecture du FICHIER echouait.
#     Un banc (tools/ps1asciicheck.py) le verifie a chaque livraison.
#
#  A QUOI CA SERT
#     Votre workspace MCreator n'est pas un depot Git. Quand je publie un
#     correctif, rien ne le fait descendre chez vous. Les quatre derniers
#     crashs venaient de la, pas du code : Gradle affichait "compileJava
#     UP-TO-DATE" -- aucune source n'a change -- et rerelancait un .class du
#     25 novembre.
#
#     Ce script fait la copie, puis il la PROUVE : il affiche l'empreinte des
#     sources avant et apres, et s'arrete en erreur si elle ne correspond pas
#     a celle attendue. Plus de supposition.
#
#  IL INSTALLE TROIS CHOSES, ET LA TROISIEME EST CELLE QU'ON OUBLIE :
#     1. les fichiers .java du mod, dans le workspace ;
#     2. le script de reparation Gradle, dans
#        %USERPROFILE%\.mcreator\gradle\init.d\
#     3. la SUPPRESSION des fichiers retires du depot. Un colis de sources
#        ajoute et ecrase, il n'efface jamais : sans cette etape, les copies
#        de DevTerrainScan.java (2964 lignes, commande /dlbscan) et de
#        SlbDiagnostics.java resteraient dans votre workspace et
#        CONTINUERAIENT DE COMPILER. Le mod fonctionne sans elles depuis le
#        28/11 : le scan etait un outil de diagnostic, il n'a plus sa place.
#
#  DEPUIS T553 IL INSTALLE AUSSI LES RESSOURCES, et c'est devenu le plus
#  important. pack.mcmeta, le descripteur NeoForge, les deux mixins.json et les
#  traductions lues en jeu ne sont pas de la decoration : perimes, ils font un
#  mod qui ne se charge pas ou qui affiche des noms bruts, SANS AUCUNE ERREUR.
#  Le script les repose et les verifie a l'octet pres.
#
#  La liste des fichiers a effacer n'est PLUS ecrite dans ce script : elle est
#  livree dans le colis (A_SUPPRIMER.txt), pour qu'une seule mise a jour du
#  depot suffise et que rien ne puisse deriver entre les deux.
#
#  UTILISATION -- clic droit sur le fichier > "Executer avec PowerShell".
#  Ou, dans une fenetre PowerShell :
#     powershell -ExecutionPolicy Bypass -File METTRE-A-JOUR.ps1
#
#  Si votre workspace n'est pas a l'endroit habituel :
#     powershell -ExecutionPolicy Bypass -File METTRE-A-JOUR.ps1 -Workspace "D:\chemin\du\workspace"
#
#  CE QUE LE SCRIPT NE FAIT PAS : il ne touche ni a vos mondes, ni a vos
#  reglages MCreator, ni a vos textures, ni a rien d'autre que
#  src\main\java, les cinq fichiers de ressources livres dans le colis, et
#  les chemins explicitement listes dans A_SUPPRIMER.txt. Il sauvegarde
#  src\main\java avant de le remplacer.

param(
    [string] $Workspace = "",
    # Revision immuable dont le colis DLB_sync.zip a ete construit et verifie par CI.
    # Pour changer de livraison, utiliser le script telecharge depuis le SHA correspondant.
    #
    # NOTE DE LIVRAISON -- cette valeur n'est PAS celle du commit qui porte ce
    # fichier (un fichier ne peut pas contenir son propre sha) : c'est celle du
    # dernier commit dont l'arbre contient le colis DLB_sync.zip annonce.
    #
    # T531 -- ELLE A ETE INVENTEE UNE FOIS, ET LE SCRIPT A ECHOUE EN 404.
    # Le 1er/12, cette ligne portait 59fdaa7f0c2b... : trente-huit caracteres
    # plausibles, aucun commit derriere. PowerShell a donc tape sur une adresse
    # inexistante et le dev n'a rien pu installer. Un SHA ne se TAPE pas : il se
    # lit. La ligne ci-dessous a ete relevee par git rev-parse, et le banc
    # tools/revcheck.py refuse desormais toute livraison dont la revision
    # n'existe pas dans ce depot.
    [string] $Revision  = "2bdd747c9e879825091eae0dd6e6324d854dc151",
    [switch] $PasDeSauvegarde,
    # Pour un appel automatise, ou la fenetre ne doit pas attendre.
    [switch] $SansPause,
    # Colis local au lieu du telechargement. Sert aux tests automatises, qui
    # doivent eprouver CE script et pas seulement le colis qu'il installe.
    [string] $Colis = ""
)

$ErrorActionPreference = "Stop"
try { chcp 65001 > $null 2>&1 } catch { }

# T504 : point fixe commun a TOUS les chemins du mod. Sous Windows un meme
# dossier a deux formes (nom court 8.3, nom long) ; deduire un chemin relatif en
# soustrayant une longueur est donc faux des que les deux formes se rencontrent.
# On ne soustrait plus : on cherche ce marqueur. Le separateur en fait partie,
# pour ne pas confondre "deepluckyblock" avec un dossier voisin.
$MarqueurPaquet = "deepluckyblock\"

function Titre($t) {
    Write-Host ""
    Write-Host ("=" * 72) -ForegroundColor DarkCyan
    Write-Host "  $t" -ForegroundColor Cyan
    Write-Host ("=" * 72) -ForegroundColor DarkCyan
}
function Ok($t)    { Write-Host "  [ok]    $t" -ForegroundColor Green }
function Info($t)  { Write-Host "  [info]  $t" -ForegroundColor Gray }
function Alerte($t){ Write-Host "  [!]     $t" -ForegroundColor Yellow }
function Erreur($t){ Write-Host "  [ECHEC] $t" -ForegroundColor Red }

# ---------------------------------------------------------------------
#  SORTIE DU SCRIPT -- pourquoi tout ce ceremonial pour un "exit"
#     Lance par "Executer avec PowerShell", Windows ferme la fenetre des
#     que le script se termine. La premiere version disparaissait donc avant
#     qu'on ait pu lire l'empreinte -- c'est-a-dire avant d'avoir montre la
#     seule chose qu'elle existait pour montrer. Et les trois chemins
#     d'erreur se refermaient encore plus vite, en silence.
#     Desormais : tout est transcrit dans un fichier qui survit a la
#     fermeture, et la fenetre attend une touche avant de partir.
# ---------------------------------------------------------------------
# GetFolderPath('Desktop') renvoie une chaine VIDE quand il n'y a pas de
# bureau : Join-Path refuse alors un chemin vide et le script mourait AVANT
# d'avoir affiche quoi que ce soit. On teste le prefixe, pas le fichier.
$bureau = [Environment]::GetFolderPath('Desktop')
$dossierRapport = if ($bureau -and (Test-Path $bureau)) { $bureau } else { $env:USERPROFILE }
if (-not $dossierRapport) { $dossierRapport = "." }
$rapport = Join-Path $dossierRapport "DLB_mise_a_jour.txt"
$transcription = $false
try { Start-Transcript -Path $rapport -Force | Out-Null; $transcription = $true } catch { }

# T548 : UNE ERREUR NON PREVUE DOIT DIRE OU ELLE A EU LIEU.
#
# Le script tourne en ErrorActionPreference = "Stop" : la moindre erreur arrete
# tout. Le 3/12, le banc PowerShell de la CI a rendu "code de sortie 1" avec
# neuf lignes de sortie et AUCUNE explication -- le script etait mort entre le
# titre de l'etape 2 et le premier message de cette etape. C'est exactement le
# defaut reproche a la version du 26/11 : un echec muet.
#
# Ce trap ne remplace pas les try/catch deja presents : il attrape ce qui leur
# echappe. Et il fonctionne pour la CI comme pour le joueur, ce qui est le but :
# un diagnostic qu'on ne peut pas lire n'a pas de valeur.
trap {
    # T549 : UNE SEULE LIGNE. GitHub ne conserve qu'une dizaine d'annotations
    # par job et garde les PREMIERES : un message en cinq lignes voit sa fin
    # coupee, et c'est justement le detail qui manque. Le banc, lui, remonte
    # deja la fin de la sortie ; ce trap n'a qu'a tenir sur une ligne avec le
    # numero de ligne ET le message.
    $ou = $_.InvocationInfo
    Write-Host ("  [ECHEC] ligne " + $ou.ScriptLineNumber + " : " + $_.Exception.Message)
    Write-Host "  Le workspace peut etre dans un etat intermediaire : relancez ce script."
    exit 1
}

function Fin([int] $code) {    Write-Host ""
    if ($transcription) {
        try { Stop-Transcript | Out-Null } catch { }
        Write-Host "  Compte rendu complet enregistre dans :" -ForegroundColor Gray
        Write-Host "    $rapport" -ForegroundColor White
        Write-Host "  (envoyez-moi ce fichier si quelque chose cloche)" -ForegroundColor Gray
    }
    if (-not $SansPause) {
        Write-Host ""
        Write-Host "  --- Appuyez sur Entree pour fermer cette fenetre ---" -ForegroundColor DarkCyan
        try { Read-Host | Out-Null } catch { Start-Sleep -Seconds 30 }
    }
    exit $code
}

# ---------------------------------------------------------------------
#  Empreinte des sources Java.
#  Meme definition que tools\empreinte_sources.py et que le script Gradle :
#  chemins relatifs tries en ordre d'OCTETS ; pour chacun, octets du chemin,
#  saut de ligne, octets du fichier, saut de ligne ; SHA-1 ; 12 hex.
#  Lecture en octets : ni l'encodage ni les fins de ligne n'entrent en jeu,
#  donc la valeur est la meme sous Windows et sous Linux.
#  Le tri passe par un encodage decimal a 3 chiffres par octet, parce que le
#  tri par defaut de PowerShell depend de la culture et ignore la casse : il
#  donnerait un ordre different, donc une empreinte differente.
# ---------------------------------------------------------------------
function Get-Empreinte([string] $racineJava) {
    if (-not (Test-Path $racineJava)) { return @{ hash = "(absent)"; n = 0 } }
    $base = (Resolve-Path $racineJava).Path.TrimEnd('\')
    $fichiers = Get-ChildItem -Path $base -Filter *.java -Recurse -File
    $liste = @()
    foreach ($f in $fichiers) {
        # T504 : LA CAUSE DE L'EMPREINTE FAUSSE ETAIT ICI.
        # $base vient de Resolve-Path, $f.FullName de Get-ChildItem : sous
        # Windows ces deux chaines peuvent avoir deux formes du meme dossier
        # (nom court 8.3 / nom long). $f.FullName.Substring($base.Length + 1)
        # decalait alors TOUS les chemins relatifs, et l'empreinte calculee ne
        # correspondait plus a celle du colis -- le script concluait "les
        # sources ne correspondent PAS" alors qu'elles etaient bonnes. Le banc
        # Windows l'a reproduit ; chez le dev, les deux formes coincidaient.
        # On cherche le point fixe au lieu de soustraire une longueur.
        $i = $f.FullName.IndexOf($MarqueurPaquet)
        if ($i -lt 0) { continue }
        $rel = $f.FullName.Substring($i).Replace('\', '/')
        $liste += [pscustomobject]@{
            rel = $rel
            full = $f.FullName
            tri = (([System.Text.Encoding]::UTF8.GetBytes($rel) |
                    ForEach-Object { $_.ToString("000") }) -join '')
        }
    }
    if ($liste.Count -gt 1) { $liste = $liste | Sort-Object -Property tri }
    $flux = New-Object System.IO.MemoryStream
    foreach ($e in $liste) {
        $c = [System.Text.Encoding]::UTF8.GetBytes($e.rel)
        $flux.Write($c, 0, $c.Length)
        $flux.WriteByte(10)
        $d = [System.IO.File]::ReadAllBytes($e.full)
        $flux.Write($d, 0, $d.Length)
        $flux.WriteByte(10)
    }
    $flux.Position = 0
    $sha = [System.Security.Cryptography.SHA1]::Create()
    $h = $sha.ComputeHash($flux)
    $flux.Dispose(); $sha.Dispose()
    $hex = ($h | ForEach-Object { $_.ToString("x2") }) -join ''
    return @{ hash = $hex.Substring(0, 12); n = $liste.Count }
}

Titre "Deep Lucky Block - mise a jour du workspace MCreator"

# ---------------------------------------------------------------------
#  1) Trouver le workspace
# ---------------------------------------------------------------------
Titre "1/8  Localisation du workspace"

# ---------------------------------------------------------------------
#  T554 -- GARDE SUR LES PARAMETRES : LE MODE D'ECHEC DU 5/12.
#
#  Ce script a ete colle dans une fenetre PowerShell au lieu d'etre execute
#  comme fichier. Chaque ligne est alors une COMMANDE : "param(" s'ouvre, le
#  bloc ne se referme jamais, et PowerShell abandonne en signalant une erreur
#  de syntaxe a la ligne 2. Tout ce qui suit s'execute quand meme, avec des
#  variables VIDES. Resultat observe chez le dev :
#
#      source : https://raw.githubusercontent.com/.../neoforge//deliverables/DLB_sync.zip
#      [ECHEC] telechargement impossible : 404: Not Found
#
#  Deux defauts distincts, tous deux corriges ici :
#
#   a) L'ADRESSE AVAIT UN DOUBLE SLASH. Une variable vide au milieu d'une URL
#      ne fait pas d'erreur : elle fabrique une adresse plausible et fausse.
#      Le script ne doit pas partir sur une revision vide, un point c'est tout.
#
#   b) LE MESSAGE ACCUSAIT LE RESEAU. "Verifiez la connexion" alors que la
#      connexion etait bonne et que c'est le script qui etait incomplet. Un
#      diagnostic faux coute plus cher qu'aucun diagnostic : il envoie
#      chercher au mauvais endroit, et il fait perdre confiance dans les
#      vrais. Un 404 sur une revision vide n'est pas un probleme de reseau.
# ---------------------------------------------------------------------
if (-not $Revision -or $Revision.Trim().Length -ne 40) {
    Erreur "ce script est incomplet : la revision du colis est vide ou invalide."
    Info   ("revision lue : '" + $Revision + "'  (40 caracteres attendus)")
    Info   "Cause la plus probable : le CONTENU du script a ete COLLE dans la console"
    Info   "au lieu d'etre execute comme un fichier. Un param() colle ne tient pas."
    Info   "Telechargez le fichier, puis clic droit > Executer avec PowerShell."
    Fin 1
}

if ($Workspace -eq "") {
    $racine = Join-Path $env:USERPROFILE "MCreatorWorkspaces"
    $prefere = Join-Path $racine "deep_lucky_block-neoforge-1.21.1"
    if (Test-Path (Join-Path $prefere "src\main\java")) {
        $Workspace = $prefere
    } elseif (Test-Path $racine) {
        $trouve = Get-ChildItem -Path $racine -Directory -ErrorAction SilentlyContinue |
                  Where-Object { Test-Path (Join-Path $_.FullName "src\main\java\deepluckyblock") } |
                  Select-Object -First 1
        if ($trouve) { $Workspace = $trouve.FullName }
    }
}
if ($Workspace -eq "" -or -not (Test-Path (Join-Path $Workspace "src\main\java"))) {
    Erreur "workspace MCreator introuvable."
    Info "Relancez en donnant le chemin, par exemple :"
    Info '  powershell -ExecutionPolicy Bypass -File METTRE-A-JOUR.ps1 -Workspace "C:\Users\Nazario Delucci\MCreatorWorkspaces\deep_lucky_block-neoforge-1.21.1"'
    Fin 1
}
# T504 : UNE SEULE FORME DE CHEMIN, POUR TOUT.
# Windows designe le meme dossier de deux facons : nom court 8.3
# (C:\Users\RUNNER~1\...) et nom long. %TEMP% est court, un dossier choisi a
# la main est long. Si deux racines resolues separement n'ont pas la meme
# forme, leurs longueurs ne se correspondent plus : toute arithmetique de
# sous-chaine sur un chemin derive devient fausse EN SILENCE. C'est ce que le
# banc a montre ("va\va\deepluckyblock\..."), et chez le dev le dossier est
# long des deux cotes, donc le defaut y restait invisible.
$Workspace = (Resolve-Path -LiteralPath $Workspace).ProviderPath
Ok "workspace : $Workspace"

$avant = Get-Empreinte (Join-Path $Workspace "src\main\java")
Info "empreinte actuelle : $($avant.hash)  ($($avant.n) fichiers)"

# MCreator utilise son propre GRADLE_USER_HOME. C'est la, et nulle part
# ailleurs, que Gradle lit les scripts d'initialisation.
$gradleHome = Join-Path $env:USERPROFILE ".mcreator\gradle"
if (-not (Test-Path $gradleHome)) { $gradleHome = Join-Path $env:USERPROFILE ".gradle" }
$initDir = Join-Path $gradleHome "init.d"
Info "scripts d'init Gradle : $initDir"

# ---------------------------------------------------------------------
#  2) Telecharger le colis de synchronisation (environ 2 Mo)
# ---------------------------------------------------------------------
Titre "2/8  Telechargement"

$travail = Join-Path $env:TEMP ("dlb_maj_" + (Get-Date -Format "yyyyMMdd_HHmmss"))
New-Item -ItemType Directory -Path $travail -Force | Out-Null
$zip = Join-Path $travail "DLB_sync.zip"

if ($Colis -ne "") {
    # Colis local : sert aux tests automatises (voir tools/ps1execcheck.py).
    if (-not (Test-Path $Colis)) { Erreur "colis local introuvable : $Colis"; Fin 1 }
    Copy-Item -Path $Colis -Destination $zip -Force
    Ok "colis local utilise : $Colis"
} else {
    $url = "https://raw.githubusercontent.com/Deepie1/dlbv1.21.1neoforge/$Revision/deliverables/DLB_sync.zip"
    Info "source : $url"
    try {
        [Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
        $ProgressPreference = 'SilentlyContinue'
        Invoke-WebRequest -Uri $url -OutFile $zip -UseBasicParsing
    } catch {
        # T554 : ne pas accuser le reseau sans preuve. Un 404 dit que l'ADRESSE
        # est fausse ; une erreur DNS ou un delai disent que le RESEAU l'est.
        $msg = "$_"
        Erreur "telechargement impossible : $msg"
        if ($msg -match "404") {
            Alerte "404 = l'adresse demandee n'existe pas. Ce n'est PAS un probleme"
            Alerte "de connexion : le fichier nomme n'est pas a cette revision."
            Info   "adresse essayee : $url"
            Info   "Si l'adresse contient deux slashs qui se suivent (//), la"
            Info   "revision est vide : le script a ete mal lance, pas mal livre."
        } else {
            Info "Verifiez la connexion, ou telechargez le fichier a la main depuis"
            Info "l'adresse ci-dessus, placez-le a cote de ce script et relancez."
        }
        Info "Une copie locale se passe du reseau : -Colis `"C:\chemin\DLB_sync.zip`""
        Fin 1
    }
    Ok ("colis recu (" + [math]::Round((Get-Item $zip).Length / 1MB, 1) + " Mo)")
}

# T504 (suite) : LE TEST DU BANC M'A MENTI, ET M'A MONTRE POURQUOI.
#
# Le banc construit son colis dans un dossier temporaire et le passe a -Colis.
# Sous Windows, %TEMP% contient un chemin COURT (C:\Users\RUNNER~1\...). Le
# reglage a accepte ce fichier... puis le script a echoue en E1, E3 et E6.
# Cause : $MyInvocation.MyCommand.Path rend le chemin LONG, tandis que
# Join-Path, Test-Path et Split-Path travaillent avec celui qu'on leur a donne.
# Deux formes du meme chemin se melangent, les prefixes ne se correspondent
# plus, et TOUS les chemins derives deviennent faux. Chez le dev le dossier est
# long des deux cotes, donc le defaut restait invisible -- y compris pour moi.
#
# On ne peut pas exiger des chemins sans "~" : c'est le cas de %TEMP%. On
# normalise donc UNE FOIS, ici : tout ce qui suit part de cette forme.
$Colis = if ($Colis -ne "") { (Resolve-Path -LiteralPath $Colis).ProviderPath } else { "" }
$extrait = Join-Path $travail "colis"

# T504 : PLUS D'Expand-Archive.
#     Le banc qui execute ce script sous Windows PowerShell 5.1 a rendu :
#         + FullyQualifiedErrorId : MethodCountCouldNotFindBest,Expand-Archive
#     Autrement dit l'applet cmdlet n'arrive pas a choisir sa surcharge .NET et
#     leve une MethodException. Comme le script tourne en
#     ErrorActionPreference = "Stop", il mourait sur place, avec une trace
#     brute et sans un mot d'explication : exactement le defaut T503 qu'on
#     venait de corriger, par une autre porte. Cette etape n'avait jamais ete
#     executee : les runs precedents telechargeaient chez le dev, pas ici.
#
#     On appelle donc directement la classe .NET, dont la surcharge ne depend
#     d'aucune resolution de type cote PowerShell. C'est le meme decompresseur,
#     sans l'ambiguite. Repli sur Expand-Archive si l'assembly manque (Windows
#     ancien), et message clair si tout echoue.
try {
    Add-Type -AssemblyName System.IO.Compression.FileSystem -ErrorAction Stop
    New-Item -ItemType Directory -Path $extrait -Force | Out-Null
    [System.IO.Compression.ZipFile]::ExtractToDirectory($zip, $extrait)
} catch {
    Alerte "decompression .NET impossible ($($_.Exception.Message)) -- repli sur Expand-Archive"
    try {
        Expand-Archive -Path $zip -DestinationPath $extrait -Force
    } catch {
        Erreur "le colis n'a pas pu etre decompresse : $($_.Exception.Message)"
        Info "Verifiez que le fichier telecharge n'est pas vide ni tronque :"
        Info "  $zip"
        Alerte "Le workspace n'a PAS ete modifie."
        Fin 1
    }
}
$srcJava = Join-Path $extrait "src\main\java"
if (-not (Test-Path $srcJava)) {
    Erreur "colis inattendu : src\main\java absent apres decompression."
    Alerte "Le workspace n'a PAS ete modifie."
    Fin 1
}

# L'empreinte attendue voyage DANS le colis : elle ne depend pas d'une valeur
# recopiee a la main dans un message, qui pourrait etre celle d'hier.
$attendu = (Get-Content (Join-Path $extrait "EMPREINTE.txt") -Raw).Trim().Split(' ')[0]
Info "empreinte attendue : $attendu"

if ($attendu -eq $avant.hash) {
    Alerte "vos sources Java sont DEJA a la bonne version ($attendu)."
    Info "On continue quand meme : le script de reparation et les classes"
    Info "compilees sont peut-etre perimes, eux."
}

# ---------------------------------------------------------------------
#  3) Sauvegarde
# ---------------------------------------------------------------------
Titre "3/8  Sauvegarde de l'existant"

# T503 : LA SAUVEGARDE NE DOIT JAMAIS ARRETER LA MISE A JOUR.
# Elle est la pour proteger, pas pour bloquer : un disque plein, un antivirus
# qui verrouille un fichier, et le script s'arretait AVANT d'avoir installe
# quoi que ce soit. On previent, et on continue.
if ($PasDeSauvegarde) {
    Alerte "sauvegarde desactivee (-PasDeSauvegarde)"
} else {
    $sauve = Join-Path $Workspace ("src_main_java_sauvegarde_" + (Get-Date -Format "yyyyMMdd_HHmmss"))
    try {
        Copy-Item -Path (Join-Path $Workspace "src\main\java") -Destination $sauve -Recurse -Force
        Ok "ancien src\main\java copie dans :"
        Info "  $sauve"
        Info "(supprimable une fois que tout fonctionne)"
    } catch {
        Alerte "sauvegarde impossible ($($_.Exception.Message)) -- on continue."
        Alerte "Les sources actuelles seront remplacees SANS copie de secours."
    }
}

# ---------------------------------------------------------------------
#  4) Installer les sources Java, PUIS retirer celles qui ont disparu.
#     L'ordre compte : on cree d'abord un arbre complet et coherent, on
#     supprime ensuite. L'inverse laisserait, pendant quelques secondes, un
#     workspace ou CrimsonLakeStructureSpawnProcedure appelle un
#     StructureTerrainPrep qui n'existe pas encore.
# ---------------------------------------------------------------------
Titre "4/8  Installation des sources Java"

$dstJava = Join-Path $Workspace "src\main\java"

# T503 : L'INSTALLATION EST LE COEUR DU SCRIPT, ELLE DOIT ETRE ENTIEREMENT
# COUVERTE. Le 28/11, une seule instruction d'ENTRETIEN (un Remove-Item sur un
# chemin mal forme) a interrompu le script au milieu : les sources etaient bien
# installees, mais le script de reparation Gradle ne l'etait pas, les .class
# n'etaient pas invalides et la preuve d'empreinte n'a jamais ete affichee. Un
# script qui s'arrete sans le dire est pire qu'un script qui echoue : le dev
# croyait la mise a jour terminee.
try {
    Remove-Item -Path $dstJava -Recurse -Force
    New-Item -ItemType Directory -Path $dstJava -Force | Out-Null
    Copy-Item -Path (Join-Path $srcJava "*") -Destination $dstJava -Recurse -Force
    Ok ("" + (Get-ChildItem -Path $dstJava -Filter *.java -Recurse -File).Count + " fichiers .java installes")

    # T501 -- LES FICHIERS RETIRES DU DEPOT DOIVENT PARTIR AUSSI D'ICI.
    # Un colis de sources ajoute et ecrase ; il n'efface jamais. Le 28/11, deux
    # fichiers ont quitte le mod (dev/DevTerrainScan.java, le scan de terrain, et
    # SlbDiagnostics.java) et ils seraient restes sur le poste a compiler encore.
    #
    # T553 -- CETTE LISTE N'EST PLUS ECRITE ICI. Elle etait codee en dur dans le
    # script, ce qui voulait dire que chaque fichier retire du depot demandait
    # une modification du script, ET une nouvelle livraison, ET un joueur qui
    # pense a relancer. Autrement dit : la liste derivait des le lendemain.
    # Elle vient maintenant du colis lui-meme (A_SUPPRIMER.txt), donc mettre a
    # jour le colis suffit a mettre a jour le menage. Voir l'etape 5/8.

    # ---------------------------------------------------------------------
    #  4b) RE-MIROIR DU KIT  --  L'ETAPE QUI MANQUAIT, ET QUI A COUTE
    #      UN BUILD.
    #
    #  Le 28/11, le build du dev a echoue sur :
    #      DeepLuckyBlockMod.java:94: error: cannot find symbol
    #          SlbDiagnostics.banner();
    #  Alors que ce fichier etait corrige dans src\main\java depuis l'etape 4.
    #  Pourquoi ? Parce que le script Gradle de reparation ne lit PAS
    #  src\main\java : il RESTAURE 8 fichiers cadre depuis le kit du workspace,
    #      src\main\resources\deepluckyblock_patch\FIXES_MCREATOR\
    #  et il le fait a chaque build, avant compileJava. Le kit du poste etait
    #  reste sur l'ancienne version : il a donc RECOPIE l'ancien fichier par-dessus
    #  le bon, avec son appel a une classe qu'on venait de supprimer.
    #
    #  Un miroir qui n'est jamais synchronise derive. On le resynchronise ici,
    #  depuis les sources qui viennent d'etre installees : le kit redevient une
    #  copie exacte, et la restauration du build devient un no-op.
    #
    #  C'est aussi la seule protection contre l'autre moitie du probleme : un
    #  .java reste dans le kit alors qu'il a ete retire du code. Le script Gradle
    #  le recopierait, et la classe morte ressusciterait a chaque build, en
    #  silence. Ceux-la sont supprimes du kit, nommement.
    #
    #  T503 : AUCUN CHEMIN RELATIF ICI. Le 28/11, le Remove-Item du nettoyage a
    #  recu "C:\Users\...\SlbDiagnostics.java" au lieu du chemin complet et a
    #  fait echouer tout le script. On passe desormais par .FullName, et
    #  -LiteralPath partout : les crochets d'un chemin ne sont pas des jokers.
    # ---------------------------------------------------------------------
    $kitJava = Join-Path $Workspace "src\main\resources\deepluckyblock_patch\FIXES_MCREATOR\src\main\java"
    if (-not (Test-Path -LiteralPath (Split-Path $kitJava -Parent))) {
        Alerte "kit FIXES_MCREATOR absent de ce workspace -- etape 4b ignoree."
        Alerte "Le script de reparation Gradle ne pourra pas restaurer les fichiers cadre."
    } else {
        # T503 : CHAQUE FICHIER EST UN ESSAI INDEPENDANT. Un fichier verrouille
        # par un antivirus ne doit pas empecher les 223 autres d'etre alignes, ni
        # faire sauter le reste de l'etape. On compte, on liste, on continue.
        $miroirs = 0
        $ratees  = @()
        $suspects = @()
        foreach ($f in (Get-ChildItem -Path $dstJava -Filter *.java -Recurse -File)) {
            # T504 : PLUS AUCUNE ARITHMETIQUE DE SOUS-CHAINE SUR UN CHEMIN.
            #
            # L'ancienne ligne etait : $rel = $f.FullName.Substring($dstJava.Length + 1)
            # Elle suppose que la chaine de $dstJava et celle de $f.FullName ne
            # different que par un caractere. Faux des que Windows change de
            # forme : %TEMP% est un nom COURT (C:\Users\RUNNER~1\...) et
            # Get-ChildItem rend des noms LONGS. Les deux longueurs ne se
            # correspondent plus, et chaque caractere d'ecart decale TOUT le
            # chemin -- d'ou le "va\va\deepluckyblock\..." observe par le banc,
            # et l'empreinte fausse a l'arrivee.
            #
            # On ne soustrait plus : on CHERCHE. Le paquet est le point fixe,
            # quelle que soit la forme du chemin qui le precede.
            $i = $f.FullName.IndexOf($MarqueurPaquet)
            if ($i -lt 0) {
                $suspects += $f.FullName
                continue
            }
            $rel = $f.FullName.Substring($i)
            $cible = Join-Path $kitJava $rel
            try {
                $parent = Split-Path $cible -Parent
                if (-not (Test-Path -LiteralPath $parent)) {
                    New-Item -ItemType Directory -Path $parent -Force | Out-Null
                }
                Copy-Item -LiteralPath $f.FullName -Destination $cible -Force
                $miroirs++
            } catch {
                $ratees += $rel
            }
        }
        if ($suspects.Count -gt 0) {
            Erreur "$($suspects.Count) chemin(s) relatif(s) incoherent(s) : les racines " +
                   "n'ont pas la meme forme (nom court 8.3 / nom long)."
            foreach ($s in $suspects) { Alerte ("   " + $s) }
            Alerte "Rien n'a ete copie de travers : ces fichiers ont ete sautes."
            Alerte "Signalez cette ligne : c'est un defaut du script, pas du workspace."
        }
        if ($ratees.Count -eq 0) {
            Ok "$miroirs fichiers du kit alignes sur les sources installees"
        } else {
            Alerte "$miroirs fichiers alignes, $($ratees.Count) ECHEC(S) :"
            foreach ($e in $ratees) { Alerte ("   " + $e) }
            Alerte "Ces fichiers du kit restent perimes : le script Gradle pourrait"
            Alerte "recopier une ancienne version par-dessus la bonne. Relancez."
        }

        # T545 : LES DEUX RESSOURCES AUSSI.
        #
        # Le script Gradle ne restaure pas que des .java. Il recopie aussi
        #     kit\src\main\resources\META-INF\neoforge.mods.toml
        #     kit\src\main\resources\deepluckyblock.mixins.json
        # par-dessus les fichiers vivants, a chaque build. Si le kit en garde une
        # vieille copie, il la REINSTALLE -- c'est la mecanique exacte du T502,
        # appliquee aux ressources au lieu des sources. Or l'etape ci-dessus
        # n'alignait que les *.java : ces deux fichiers n'etaient jamais
        # resynchronises, et le kit du depot ne les contenait meme pas, si bien
        # que le script Gradle les sautait en silence.
        #
        # Les autres ressources du kit ne sont lues par personne : elles ne sont
        # pas recopiees ici, et le script Gradle les retire du kit au build.
        $kitRes = Join-Path $Workspace "src\main\resources\deepluckyblock_patch\FIXES_MCREATOR\src\main\resources"
        $resMi  = 0
        foreach ($r in @("META-INF\neoforge.mods.toml", "deepluckyblock.mixins.json")) {
            $srcR = Join-Path (Join-Path $Workspace "src\main\resources") $r
            if (-not (Test-Path -LiteralPath $srcR)) { continue }
            $dstR = Join-Path $kitRes $r
            try {
                $p = Split-Path $dstR -Parent
                if (-not (Test-Path -LiteralPath $p)) {
                    New-Item -ItemType Directory -Path $p -Force | Out-Null
                }
                Copy-Item -LiteralPath $srcR -Destination $dstR -Force
                $resMi++
            } catch {
                Alerte ("ressource du kit NON alignee : " + $r)
            }
        }
        if ($resMi -gt 0) { Ok "$resMi ressource(s) du kit alignee(s) sur les fichiers vivants" }

        # Les .java du kit qui n'existent plus dans le code : resurrection garantie.
        # On epargne les .java.disabled, qui n'ont pas de contrepartie par nature.
        $morts = 0
        $bloques = @()
        foreach ($k in (Get-ChildItem -Path $kitJava -Filter *.java -Recurse -File)) {
            $plein  = $k.FullName
            $j = $plein.IndexOf($MarqueurPaquet)
            if ($j -lt 0) { continue }
            $relk   = $plein.Substring($j)
            $source = Join-Path $dstJava $relk
            if (-not (Test-Path -LiteralPath $source)) {
                try {
                    Remove-Item -LiteralPath $plein -Force
                    $morts++
                    Ok ("retire du kit (classe supprimee) : " + $relk)
                } catch {
                    $bloques += $relk
                }
            }
        }
        if ($morts -eq 0 -and $bloques.Count -eq 0) { Info "aucun fichier perime dans le kit" }
        if ($bloques.Count -gt 0) {
            Alerte "$($bloques.Count) fichier(s) du kit impossible(s) a retirer :"
            foreach ($b in $bloques) { Alerte ("   " + $b) }
            Alerte "Le script Gradle les recopierait : supprimez-les a la main."
        }
    }
} catch {
    # T503 : on DIT ce qui a echoue et on CONTINUE. La suite (script Gradle,
    # invalidation, preuve) reste utile, et l'etape 7 constatera l'etat reel.
    Erreur "installation des sources interrompue : $($_.Exception.Message)"
    Alerte "Ligne fautive : $($_.InvocationInfo.ScriptLineNumber)"
    Alerte "Le workspace peut etre dans un etat intermediaire : fermez MCreator,"
    Alerte "puis relancez ce script. La sauvegarde de l'etape 3 reste valable."
}

# ---------------------------------------------------------------------
#  4c) REPARER CE QUI NE SE REPARE PAS TOUT SEUL  --  T553
#
#  Jusqu'ici le script copiait src\main\java et s'arretait la. Deux trous :
#
#   1. Les ressources du mod n'etaient JAMAIS touchees. pack.mcmeta, les
#      fichiers de mixins, le descripteur NeoForge pouvaient rester faux chez
#      le developpeur indefiniment -- et le script annoncait quand meme
#      "mise a jour terminee". Un mixins.json perime ne fait pas une erreur de
#      compilation, il fait un mod qui ne se charge pas, sans rien dire.
#      Le script ne pouvait donc pas reparer ce qu'il constatait.
#
#   2. Un fichier retire du depot SURVIVAIT sur le poste. Un colis ajoute et
#      ecrase ; il n'efface jamais. Le script se contentait de NOMMER ces
#      fichiers dans un LISEZ-MOI en esperant que quelqu'un les supprime a la
#      main. Un outil de mise a jour qui laisse le travail au joueur n'est pas
#      un outil de mise a jour.
#
#  Cette etape fait les deux, et elle dit exactement ce qu'elle fait.
#  Rien n'est supprime a l'aveugle : la liste vient du colis, chaque element
#  supprime est nomme, et la sauvegarde de src\main\java a deja eu lieu.
# ---------------------------------------------------------------------
Titre "5/8  Corrections et menage"

# -- a) Les fichiers de correction du colis, reposes puis verifies -------
$corriges = 0
$rates = @()
$racineRessources = Join-Path $extrait "src\main\resources"
if (Test-Path -LiteralPath $racineRessources) {
    $aPoser = Get-ChildItem -Path $racineRessources -File -Recurse -ErrorAction SilentlyContinue
    foreach ($f in $aPoser) {
        $i = $f.FullName.IndexOf("src\main\resources")
        if ($i -lt 0) { continue }
        $rel = $f.FullName.Substring($i)
        $cible = Join-Path $Workspace $rel
        try {
            $parent = Split-Path $cible -Parent
            if (-not (Test-Path -LiteralPath $parent)) {
                New-Item -ItemType Directory -Path $parent -Force | Out-Null
            }
            Copy-Item -LiteralPath $f.FullName -Destination $cible -Force
            # Verification reelle : meme taille ET meme empreinte que le colis.
            # Une copie qui n'aboutit pas a l'octet pres n'est pas une copie.
            $a = (Get-Item -LiteralPath $cible).Length
            $hColis = [System.BitConverter]::ToString(
                [System.Security.Cryptography.SHA256]::Create().ComputeHash(
                    [System.IO.File]::ReadAllBytes($f.FullName))).Replace("-", "")
            $hCible = [System.BitConverter]::ToString(
                [System.Security.Cryptography.SHA256]::Create().ComputeHash(
                    [System.IO.File]::ReadAllBytes($cible))).Replace("-", "")
            if ($a -eq $f.Length -and $hColis -eq $hCible) {
                $corriges++
            } else {
                $rates += $rel
            }
        } catch {
            $rates += $rel
        }
    }
}
if ($corriges -gt 0) { Ok "$corriges fichier(s) de correction repose(s) et verifie(s) a l'octet pres" }
if ($rates.Count -gt 0) {
    Alerte "$($rates.Count) correction(s) NON appliquee(s) :"
    foreach ($r in $rates) { Alerte ("   " + $r) }
    Alerte "Fermez MCreator (un fichier ouvert est verrouille), puis relancez."
}

# -- b) Le menage : ce que le colis declare perime ----------------------
# La liste est livree DANS le colis, pas ecrite ici : retirer un fichier du
# depot devient une operation sur le colis, sans toucher au script.
$listeMenage = Join-Path $extrait "A_SUPPRIMER.txt"
$effaces = 0
$bloques = @()
if (-not (Test-Path -LiteralPath $listeMenage)) {
    Info "aucune liste de menage dans le colis -- etape ignoree"
} else {
    foreach ($ligne in (Get-Content -LiteralPath $listeMenage -Encoding UTF8)) {
        $rel = $ligne.Trim()
        # T555 : UN MOTIF, PAS SEULEMENT UN CHEMIN.
        #
        # desktop.ini reapparait dans n'importe quel dossier qu'on ouvre dans
        # l'explorateur Windows : le lister a un chemin fixe en laisse toujours
        # un autre. Une entree commencant par "**/" est donc traitee comme un
        # MOTIF, cherche sous le workspace, et chaque trouve est efface.
        if ($rel.StartsWith("**/")) {
            $motif = $rel.Substring(3)
            $trouves = @(Get-ChildItem -Path $Workspace -Filter $motif -File -Recurse -Force -ErrorAction SilentlyContinue)
            foreach ($t in $trouves) {
                $vu = $t.FullName.Substring($t.FullName.IndexOf("src\"))
                try {
                    Remove-Item -LiteralPath $t.FullName -Force -ErrorAction Stop
                    $effaces++
                    Ok ("supprime (n'a plus sa place) : " + $vu)
                } catch {
                    $bloques += $vu
                }
            }
            continue
        }
        # Le caractere diese s'ecrit [char]35 : une chaine contenant un diese
        # coupe la ligne en deux pour les outils qui lisent le script ligne a
        # ligne, et fait croire a une chaine non fermee. Cout nul, ambiguite
        # nulle.
        if ($rel -eq "" -or $rel.StartsWith([string][char]35)) { continue }
        $cible = Join-Path $Workspace $rel
        if (-not (Test-Path -LiteralPath $cible)) { continue }
        try {
            Remove-Item -LiteralPath $cible -Recurse -Force -ErrorAction Stop
            $effaces++
            $vu = $rel
            $k = $vu.IndexOf("src\")
            if ($k -ge 0) { $vu = $vu.Substring($k) }
            Ok ("supprime, n'a plus sa place : " + $vu)
        } catch {
            $bloques += $rel
        }
    }
}
if ($effaces -eq 0 -and $bloques.Count -eq 0) {
    Info "rien a supprimer : le workspace ne contenait aucun fichier perime"
}
if ($bloques.Count -gt 0) {
    Alerte "$($bloques.Count) element(s) impossible(s) a supprimer :"
    foreach ($b in $bloques) { Alerte ("   " + $b) }
    Alerte "Fermez MCreator (un fichier ouvert est verrouille), puis relancez."
}

# Le dossier dev/ peut rester vide : Windows ne deplie pas les dossiers vides
# dans un ZIP, il ne gene pas la compilation, et le supprimer obligerait a
# verifier qu'il est vraiment vide. On le laisse, en le disant.
$dossierDev = Join-Path $dstJava "deepluckyblock\dev"
if (Test-Path $dossierDev) {
    $reste = Get-ChildItem -Path $dossierDev -File -Recurse -ErrorAction SilentlyContinue
    if ($reste.Count -eq 0) { Info "dossier dev\ vide (normal : son seul fichier a ete retire)" }
}

# ---------------------------------------------------------------------
#  5) Installer le script de reparation -- L'ETAPE OUBLIEE
#     Il ne vit pas dans le workspace mais dans le GRADLE_USER_HOME de
#     MCreator. Copier seulement src\ le laisse perime indefiniment, et
#     c'est precisement ce qui s'est passe : le journal du 26/11 n'avait
#     pas la ligne d'empreinte.
#     Ce script est aussi ce qui supprime les fichiers retires du depot a
#     chaque build : sans lui, une source oubliee revient.
# ---------------------------------------------------------------------
Titre "6/8  Installation du script de reparation Gradle"

$initSrc = Join-Path $extrait "src\main\resources\deepluckyblock_patch\tools\deep-lucky-block-patch.gradle"
if (-not (Test-Path $initSrc)) {
    Alerte "script de reparation absent du colis -- etape ignoree"
} else {
    New-Item -ItemType Directory -Path $initDir -Force | Out-Null
    $initDst = Join-Path $initDir "deep-lucky-block-patch.gradle"
    if ((Test-Path $initDst) -and (-not $PasDeSauvegarde)) {
        Copy-Item -Path $initDst -Destination ($initDst + ".ancien") -Force
        Info "ancienne version conservee sous deep-lucky-block-patch.gradle.ancien"
    }
    Copy-Item -Path $initSrc -Destination $initDst -Force
    Ok "installe : $initDst"

    # Le meme fichier vit aussi dans le workspace, en tant que source de
    # reference. On le synchronise pour que les deux copies ne divergent pas.
    $miroir = Join-Path $Workspace "src\main\resources\deepluckyblock_patch\tools\deep-lucky-block-patch.gradle"
    if (Test-Path (Split-Path $miroir -Parent)) {
        Copy-Item -Path $initSrc -Destination $miroir -Force
        Ok "copie de reference du workspace synchronisee"
    }
}

# T546 : le fichier que Gradle lira est VERIFIE apres la copie, pas suppose.
#
# Le 3/12, la CI a rendu "le script installe differe de celui du depot" alors
# que le colis etait bon. La cause etait une conversion de fins de ligne
# (LF -> CRLF) faite en passant d'un systeme a l'autre, et le banc compare
# desormais le TEXTE, pas les octets (T547). Ce controle-ci reste utile mais
# doit rester PETIT : sa premiere version comparait, reposait, attendait et
# recomparait -- trente lignes pour verifier une copie, et trois runs perdus
# a chercher pourquoi elle tombait. Une verification qui coute plus cher que
# ce qu'elle verifie est un defaut, pas une garantie.
$initFinal = $initDst
if (Test-Path -LiteralPath $initFinal) {
    # T551 : PAS Get-FileHash.
    #
    # Le trap du T548 a fini par nommer la panne, apres quatre runs :
    #     [ECHEC] ligne 632 : The term 'Get-FileHash' is not recognized as the
    #     name of a cmdlet, function, script file, or operable program.
    # Get-FileHash n'existe pas avant PowerShell 4.0. Le script est cense
    # tourner en 5.1 chez le joueur, mais rien ne le garantit, et une commande
    # absente ne previent pas : avec ErrorActionPreference = "Stop" elle tue le
    # script en plein milieu d'une etape qui, elle, avait reussi.
    #
    # On prend donc le calcul par .NET, present depuis PowerShell 2.0. Meme
    # lecon que pour Expand-Archive au T504 : quand une cmdlet peut manquer,
    # on appelle la classe, pas la cmdlet.
    function EmpreinteFichier([string] $chemin) {
        $flux = [System.IO.File]::OpenRead($chemin)
        try {
            $sha = [System.Security.Cryptography.SHA256]::Create()
            try {
                $octets = $sha.ComputeHash($flux)
            } finally { $sha.Dispose() }
        } finally { $flux.Dispose() }
        return (($octets | ForEach-Object { $_.ToString("x2") }) -join "")
    }
    try {
        $hColis = EmpreinteFichier $initSrc
        $hDisque = EmpreinteFichier $initFinal
        if ($hColis -eq $hDisque) {
            Ok "script d'init verifie : identique au colis"
        } else {
            Alerte "script d'init different du colis -- relancez ce script"
        }
    } catch {
        Alerte ("verification du script d'init impossible : " + $_.Exception.Message)
        Alerte "la copie a eu lieu ; seul le controle final n'a pas pu se faire."
    }
}

# ---------------------------------------------------------------------
#  6) Casser l'"UP-TO-DATE"
#     Gradle compare des horodatages. Une copie peut lui sembler plus
#     ancienne que le .class deja produit : il ne recompile alors rien et
#     relance l'ancien binaire. C'est la cause des quatre crashs.
#     On efface aussi les .class des fichiers RETIRES : ils ne seraient
#     plus jamais recompiles, donc jamais nettoyes, et resteraient dans le
#     jar du mod.
# ---------------------------------------------------------------------
Titre "7/8  Invalidation des classes compilees"

$cibles = @(
    (Join-Path $Workspace "build\classes\java\main\deepluckyblock"),
    (Join-Path $Workspace "build\tmp\compileJava")
)
$efface = 0
foreach ($c in $cibles) {
    if (Test-Path $c) {
        Remove-Item -Path $c -Recurse -Force -ErrorAction SilentlyContinue
        $efface++; Ok "supprime : $c"
    }
}
if ($efface -eq 0) { Info "rien a supprimer (pas encore compile)" }

$classesMortes = @(
    (Join-Path $Workspace "build\classes\java\main\deepluckyblock\dev\DevTerrainScan.class"),
    (Join-Path $Workspace "build\classes\java\main\deepluckyblock\SlbDiagnostics.class")
)
foreach ($k in $classesMortes) {
    if (Test-Path $k) { Remove-Item -Path $k -Force -ErrorAction SilentlyContinue; Ok ("classe morte retiree : " + (Split-Path $k -Leaf)) }
}

# T556 : heure UTC, pas heure locale. Le colis porte un horodatage fixe
# (1980-01-01) ; en ecrivant l'heure locale, un poste a l'ouest de Greenwich
# produisait une date decalee d'un jour et le contenu livre ne correspondait
# plus a celui qu'on a eprouve. UtcNow rend la copie identique partout.
Get-ChildItem -Path $dstJava -Filter *.java -Recurse -File |
    ForEach-Object { $_.LastWriteTimeUtc = [DateTime]::UtcNow }
Ok "horodatage des .java rafraichi (UTC)"

# ---------------------------------------------------------------------
#  7) Preuve
# ---------------------------------------------------------------------
Titre "8/8  Verification"

$apres = Get-Empreinte $dstJava
Write-Host ""
Write-Host "    attendu : $attendu" -ForegroundColor White
Write-Host "    obtenu  : $($apres.hash)   ($($apres.n) fichiers)" -ForegroundColor White
Write-Host "    (avant  : $($avant.hash))" -ForegroundColor DarkGray
Write-Host ""

Remove-Item -Path $travail -Recurse -Force -ErrorAction SilentlyContinue

if ($apres.hash -ne $attendu) {
    Erreur "les sources installees ne correspondent PAS au colis."
    Alerte "Cause probable : un fichier etait verrouille par MCreator ou par"
    Alerte "l'explorateur Windows. Fermez MCreator et relancez ce script."
    # T501 : le cas le plus probable n'est PAS un verrou, c'est un fichier
    # retire du depot qui survit dans le workspace. On le nomme, sinon on
    # renvoie le dev vers une fausse piste -- le defaut qu'on vient de
    # corriger dans les journaux du mod.
    $rescape = Get-ChildItem -Path $dstJava -Filter *.java -Recurse -File |
               Where-Object { $_.FullName.IndexOf($MarqueurPaquet) -ge 0 } |
               ForEach-Object { $_.FullName.Substring($_.FullName.IndexOf($MarqueurPaquet)) }
    $colis = Get-ChildItem -Path $srcJava -Filter *.java -Recurse -File |
             Where-Object { $_.FullName.IndexOf($MarqueurPaquet) -ge 0 } |
             ForEach-Object { $_.FullName.Substring($_.FullName.IndexOf($MarqueurPaquet)) }
    $en_trop = $rescape | Where-Object { $colis -notcontains $_ }
    if ($en_trop) {
        Alerte "fichier(s) present(s) ici mais ABSENT(S) du colis :"
        foreach ($e in $en_trop) { Alerte ("   " + $e) }
        Alerte "Supprimez-les a la main puis relancez : ce sont des restes d'une"
        Alerte "version precedente, et ils empechent l'empreinte de correspondre."
    }
    Fin 1
}

Ok "sources installees et verifiees : $($apres.hash)"
Write-Host ""
Write-Host "  ETAPE SUIVANTE" -ForegroundColor Cyan
Write-Host "    Relancez le jeu depuis MCreator. Dans la console, cette ligne" -ForegroundColor White
Write-Host "    doit apparaitre, juste avant la restauration des fichiers du kit :" -ForegroundColor White
Write-Host ""
Write-Host "      [DLB-PATCH] empreinte des sources Java : $attendu ($($apres.n) fichiers)" -ForegroundColor Green
Write-Host ""
Write-Host "    Cette ligne est imprimee AVANT la restauration des fichiers du kit." -ForegroundColor White
Write-Host "    Si la compilation echoue ensuite sur un 'cannot find symbol' qui" -ForegroundColor White
Write-Host "    designe une classe pourtant presente ici, c'est le KIT qui est" -ForegroundColor White
Write-Host "    perime : relancez ce script, son etape 4b le resynchronise." -ForegroundColor White
Write-Host ""
Write-Host "    - ligne ABSENTE      : Gradle ne lit pas $initDir" -ForegroundColor White
Write-Host "    - empreinte AUTRE    : Gradle ne lit pas $dstJava" -ForegroundColor White
Write-Host "    Dans les deux cas, envoyez-moi juste cette ligne : elle suffit." -ForegroundColor White
Write-Host ""
Write-Host "    Vous devez aussi voir, au premier build, la disparition de l'outil" -ForegroundColor White
Write-Host "    de scan : le mod n'a plus la commande /dlbscan, et plus de banniere" -ForegroundColor White
Write-Host "    [SLB-V8] au demarrage. C'est voulu." -ForegroundColor White
Write-Host ""
Fin 0
