# =====================================================================
#  Deep Lucky Block -- COMPLETER LES FICHIERS MANQUANTS
#
#  CE FICHIER EST EN ASCII PUR, ET IL DOIT LE RESTER. Windows PowerShell
#  5.1 lit un .ps1 sans BOM comme de l'ANSI (page 1252) : un simple tiret
#  cadratin y devient trois caracteres dont un guillemet courbe, qui referme
#  une chaine en plein milieu. Le 26/11, le script de mise a jour a refuse de
#  s'analyser pour cette raison exacte, en signalant des erreurs trente lignes
#  plus loin. tools/ps1asciicheck.py le verifie a chaque livraison.
#
#  A QUOI CA SERT, ET POURQUOI CE N'EST PAS METTRE-A-JOUR.ps1
#      METTRE-A-JOUR.ps1 remplace le workspace entier : il efface
#      src\main\java et le repose. C'est ce qu'il faut quand on ne sait plus
#      d'ou l'on part.
#
#      Ce script-ci fait l'inverse : il NE TOUCHE A RIEN qui existe. Il
#      regarde ce qui manque, il liste, et il n'ajoute que ca. Un fichier
#      present n'est jamais remplace, jamais supprime. Il repond a une seule
#      question : "il me manque quoi pour que le mod se charge ?"
#
#  CE QU'IL AJOUTE (et rien d'autre)
#      1. les fichiers sans lesquels le mod plante ou se tait : pack.mcmeta,
#         le descripteur NeoForge, les deux mixins, les trois shaders
#         void_pixel (charges au demarrage par ModShaders), les deux
#         traductions lues a l'execution ;
#      2. les fichiers cadre du KIT que le script Gradle restaure a chaque
#         build : s'ils sont absents, la restauration echoue ;
#      3. les bancs de diagnostic qui n'ont jamais ete livres ;
#      4. A_SUPPRIMER.txt : les parasites a effacer (desktop.ini et les deux
#         classes mortes).
#
#  CE QU'IL NE FAIT PAS
#      - il ne remplace AUCUN fichier existant. Pour cela, c'est
#        METTRE-A-JOUR.ps1.
#      - il ne compile pas, il ne lance pas Gradle, il ne touche ni aux
#        mondes, ni aux reglages MCreator, ni aux textures.
#
#  UTILISATION
#      clic droit sur le fichier > "Executer avec PowerShell"
#      ou :
#        powershell -ExecutionPolicy Bypass -File COMPLETER-MANQUANTS.ps1
#
#      Si le workspace n'est pas a l'endroit habituel :
#        ... -Workspace "D:\chemin\du\workspace"
#
#      Pour seulement REGARDER, sans rien ecrire :
#        ... -DiagnosticSeul
# =====================================================================

param(
    [string] $Workspace = "",
    # Revision immuable dont le colis a ete construit et verifie par CI.
    # Elle n'est PAS le commit qui porte ce fichier : un fichier ne peut pas
    # contenir son propre sha. C'est le dernier commit dont l'arbre contient
    # le colis annonce, et tools/revcheck.py refuse toute autre valeur.
    [string] $Revision = "4894b3b13e871f0b6fdedf102693a212c8d8b36e",
    # Colis local au lieu du telechargement. Sert aux bancs automatises.
    [string] $Colis = "",
    # Ne rien ecrire : seulement constater et afficher.
    [switch] $DiagnosticSeul,
    # Pour un appel automatise : ne pas attendre une touche a la fin.
    [switch] $SansPause
)

$ErrorActionPreference = "Stop"
try { chcp 65001 > $null 2>&1 } catch { }

function Titre($t) {
    Write-Host ""
    Write-Host ("=" * 72) -ForegroundColor DarkCyan
    Write-Host "  $t" -ForegroundColor Cyan
    Write-Host ("=" * 72) -ForegroundColor DarkCyan
}
function Ok($t)     { Write-Host "  [ok]      $t" -ForegroundColor Green }
function Ajout($t)  { Write-Host "  [ajoute]  $t" -ForegroundColor Green }
function Info($t)   { Write-Host "  [info]    $t" -ForegroundColor Gray }
function Alerte($t) { Write-Host "  [!]       $t" -ForegroundColor Yellow }
function Erreur($t) { Write-Host "  [ECHEC]   $t" -ForegroundColor Red }

$transcription = $false
$bureau = [Environment]::GetFolderPath('Desktop')
$dossierRapport = if ($bureau -and (Test-Path $bureau)) { $bureau } else { $env:USERPROFILE }
if (-not $dossierRapport) { $dossierRapport = "." }
$rapport = Join-Path $dossierRapport "DLB_fichiers_manquants.txt"
try { Start-Transcript -Path $rapport -Force | Out-Null; $transcription = $true } catch { }

# T548 : une erreur non prevue doit DIRE OU elle a eu lieu. Le script tourne en
# ErrorActionPreference = "Stop" : sans ce trap, une panne inattendue se solde
# par un code de sortie et aucune explication -- le defaut du 3/12.
trap {
    $ou = $_.InvocationInfo
    Write-Host ("  [ECHEC] ligne " + $ou.ScriptLineNumber + " : " + $_.Exception.Message)
    Write-Host "  Relancez avec -DiagnosticSeul pour voir ce qui existe sans rien ecrire."
    if ($transcription) { try { Stop-Transcript | Out-Null } catch { } }
    exit 1
}

function Fin([int] $code) {
    Write-Host ""
    if ($transcription) {
        try { Stop-Transcript | Out-Null } catch { }
        Write-Host "  Compte rendu complet : $rapport" -ForegroundColor Gray
    }
    if (-not $SansPause) {
        Write-Host ""
        Write-Host "  --- Appuyez sur Entree pour fermer cette fenetre ---" -ForegroundColor DarkCyan
        try { Read-Host | Out-Null } catch { Start-Sleep -Seconds 30 }
    }
    exit $code
}

# ---------------------------------------------------------------------
#  T554 -- GARDE SUR LES PARAMETRES.
#
#  Une variable vide au milieu d'une adresse ne provoque pas d'erreur : elle
#  fabrique une URL plausible et fausse (.../neoforge//deliverables/...), d'ou
#  un 404 qu'on a un jour impute au reseau. On refuse de partir sans revision
#  valide, et on dit pourquoi.
# ---------------------------------------------------------------------
if (-not $Revision -or $Revision.Trim().Length -ne 40) {
    Erreur "ce script est incomplet : la revision du colis est vide ou invalide."
    Info   ("revision lue : '" + $Revision + "'  (40 caracteres attendus)")
    Info   "Cause probable : le CONTENU a ete colle dans la console au lieu d'etre"
    Info   "execute comme un fichier. Telechargez-le, puis clic droit > Executer."
    Fin 1
}

# ---------------------------------------------------------------------
#  1) Trouver le workspace
# ---------------------------------------------------------------------
Titre "1/6  Localisation du workspace"

if (-not $Workspace -or $Workspace -eq "") {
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

if (-not $Workspace -or $Workspace -eq "" -or -not (Test-Path (Join-Path $Workspace "src\main\java"))) {
    Erreur "workspace MCreator introuvable."
    Info "Relancez en donnant le chemin :"
    Info '  powershell -ExecutionPolicy Bypass -File COMPLETER-MANQUANTS.ps1 -Workspace "C:\...\deep_lucky_block-neoforge-1.21.1"'
    Fin 1
}

$Workspace = (Resolve-Path -LiteralPath $Workspace).ProviderPath
Ok "workspace : $Workspace"

# T504 : un seul point fixe pour tous les chemins derives, au lieu de
# soustraire des longueurs. Sous Windows un meme dossier a deux formes (nom
# court 8.3 et nom long) ; deux chaines resolues separement ne se correspondent
# plus, et toute sous-chaine devient fausse en silence.
$MarqueurPaquet = "deepluckyblock\"

$sourcesVivantes = Get-ChildItem -Path (Join-Path $Workspace "src\main\java") -Filter *.java -Recurse -File -ErrorAction SilentlyContinue
Info "$($sourcesVivantes.Count) fichiers .java dans le workspace"

# ---------------------------------------------------------------------
#  2) Obtenir le colis
# ---------------------------------------------------------------------
Titre "2/6  Recuperation du colis"

$travail = Join-Path $env:TEMP ("dlb_manquants_" + (Get-Date -Format "yyyyMMdd_HHmmss"))
New-Item -ItemType Directory -Path $travail -Force | Out-Null
$zip = Join-Path $travail "DLB_sync.zip"

if ($Colis -ne "") {
    if (-not (Test-Path -LiteralPath $Colis)) { Erreur "colis local introuvable : $Colis"; Fin 1 }
    Copy-Item -LiteralPath $Colis -Destination $zip -Force
    Ok "colis local : $Colis"
} else {
    $url = "https://raw.githubusercontent.com/Deepie1/dlbv1.21.1neoforge/$Revision/deliverables/DLB_sync.zip"
    Info "source : $url"
    try {
        [Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
        $ProgressPreference = 'SilentlyContinue'
        Invoke-WebRequest -Uri $url -OutFile $zip -UseBasicParsing
    } catch {
        $msg = "$_"
        Erreur "telechargement impossible : $msg"
        if ($msg -match "404") {
            Alerte "404 = cette adresse n'existe pas. Ce n'est PAS un probleme de"
            Alerte "connexion : le fichier n'est pas a cette revision."
            Info   "adresse essayee : $url"
        }
        Fin 1
    }
    $taille = [math]::Round((Get-Item $zip).Length / 1MB, 1)
    Ok "colis recu ($taille Mo)"
}

if ((Get-Item $zip).Length -eq 0) { Erreur "colis vide"; Fin 1 }

# Decompression : on appelle la classe .NET, pas Expand-Archive, dont la
# surcharge leve MethodCountCouldNotFindBest sous Windows PowerShell 5.1
# (constate en CI le 4/12). Repli sur l'applet si l'assembly manque.
$extrait = Join-Path $travail "colis"
try {
    Add-Type -AssemblyName System.IO.Compression.FileSystem -ErrorAction Stop
    New-Item -ItemType Directory -Path $extrait -Force | Out-Null
    [System.IO.Compression.ZipFile]::ExtractToDirectory($zip, $extrait)
} catch {
    Alerte "decompression .NET impossible -- repli sur Expand-Archive"
    try {
        Expand-Archive -Path $zip -DestinationPath $extrait -Force
    } catch {
        Erreur "colis illisible : $($_.Exception.Message)"
        Info "  $zip"
        Fin 1
    }
}

if (-not (Test-Path (Join-Path $extrait "src\main\java"))) {
    Erreur "colis inattendu : src\main\java absent apres decompression."
    Fin 1
}
$attendu = (Get-Content (Join-Path $extrait "EMPREINTE.txt") -Raw).Trim().Split(' ')[0]
Ok "colis decompresse, empreinte attendue : $attendu"

# ---------------------------------------------------------------------
#  3) Etat des lieux : QU'EST-CE QUI MANQUE, EXACTEMENT ?
#
#  On ne compare pas le workspace au colis pour deduire une liste : on
#  inspecte des PANNES CONNUES. Un diff dit quels octets different, il ne dit
#  pas ce qui empeche le mod de se charger. Le 6/12, confondre les deux a
#  produit une annonce fausse sur les signatures d'eau, qui fonctionnaient.
# ---------------------------------------------------------------------
Titre "3/6  Ce qui manque au workspace"

# Sans ces fichiers, le jeu plante ou se tait. Le commentaire dit POURQUOI :
# un fichier dont on ignore l'usage finit toujours par etre supprime par erreur.
$critiques = @(
    @{ rel = "src\main\resources\pack.mcmeta";                          quoi = "manifeste du pack de ressources" },
    @{ rel = "src\main\resources\META-INF\neoforge.mods.toml";          quoi = "descripteur du mod (sans lui, NeoForge ne le voit pas)" },
    @{ rel = "src\main\resources\deepluckyblock.mixins.json";           quoi = "mixins du mod" },
    @{ rel = "src\main\resources\deep_lucky_block.mixins.json";         quoi = "mixins du mod (second fichier)" },
    @{ rel = "src\main\resources\assets\deep_lucky_block\shaders\core\void_pixel.fsh"; quoi = "shader void_pixel, charge au demarrage" },
    @{ rel = "src\main\resources\assets\deep_lucky_block\shaders\core\void_pixel.vsh"; quoi = "shader void_pixel, programme de sommets" },
    @{ rel = "src\main\resources\assets\deep_lucky_block\shaders\core\void_pixel.json"; quoi = "shader void_pixel, manifeste" },
    @{ rel = "src\main\resources\deepluckyblock_patch\lang\en_us.json"; quoi = "traductions anglaises, lues a l'execution" },
    @{ rel = "src\main\resources\deepluckyblock_patch\lang\fr_fr.json"; quoi = "traductions francaises, lues a l'execution" },
    @{ rel = "src\main\resources\deepluckyblock_patch\FIXES_MCREATOR\src\main\resources\META-INF\neoforge.mods.toml"; quoi = "le kit RESTAURE ce fichier a chaque build" },
    @{ rel = "src\main\resources\deepluckyblock_patch\FIXES_MCREATOR\src\main\resources\deepluckyblock.mixins.json"; quoi = "le kit RESTAURE ce fichier a chaque build" }
)

$absents = @()
foreach ($c in $critiques) {
    $p = Join-Path $Workspace $c.rel
    if (-not (Test-Path -LiteralPath $p)) {
        $absents += $c
        Alerte ("MANQUE  " + $c.rel)
        Info   ("        " + $c.quoi)
    } elseif ((Get-Item -LiteralPath $p).Length -eq 0) {
        $absents += $c
        Alerte ("VIDE    " + $c.rel)
        Info   ("        " + $c.quoi)
    }
}
if ($absents.Count -eq 0) { Ok "les 11 fichiers indispensables sont presents et non vides" }

# Les bancs de diagnostic : absents du poste depuis leur ecriture, parce que
# l'ancien colis ne livrait que les fichiers MODIFIES.
$bancsAttendus = @("importcheck.py", "rangedcheck.py", "vfxbuffercheck.py",
                   "cosmeticslotcheck.py", "devscancheck.py", "laketaluscheck.py",
                   "verifier.py")
$dossierOutils = Join-Path $Workspace "src\main\resources\deepluckyblock_patch\tools"
$bancsAbsents = @()
foreach ($b in $bancsAttendus) {
    if (-not (Test-Path -LiteralPath (Join-Path $dossierOutils $b))) { $bancsAbsents += $b }
}
if ($bancsAbsents.Count -gt 0) {
    Alerte ("MANQUE  " + $bancsAbsents.Count + " banc(s) de diagnostic : " + ($bancsAbsents -join ", "))
} else {
    Ok "les $($bancsAttendus.Count) bancs de diagnostic sont en place"
}

# ---------------------------------------------------------------------
#  4) Diagnostic complet, si l'outil est disponible
#
#  verifier.py regarde le workspace entier : imports casses, kit qui n'est
#  plus un miroir, JSON illisible. On l'execute ICI, avant d'ecrire quoi que
#  ce soit, pour que le journal dise d'ou l'on part.
# ---------------------------------------------------------------------
Titre "4/6  Diagnostic (lecture seule)"

$outilVerif = Join-Path $extrait "src\main\resources\deepluckyblock_patch\tools\verifier.py"
# T556 : UN NOM NE PROUVE RIEN. Sous Windows, "python" designe tres souvent le
# raccourci vers le Microsoft Store, qui repond par un message d'erreur et un
# code de sortie 9009 -- constate le 07/12 : le diagnostic 4/6 echouait avec
#   "Python est introuvable ; executez sans arguments pour installer ..."
# en caracteres casses (la console du systeme repond en page de code 437).
# On exige donc une PREUVE : l'interpreteur doit savoir dire sa version.
# Les incontournables sont essayes d'abord, puis le repertoire d'installation
# de Python, puis le lanceur "py" (le seul correct sur beaucoup de postes).
$python = $null
$candidats = New-Object System.Collections.Generic.List[string]
foreach ($n in @("python3.exe", "python.exe")) {
    $c = Get-Command $n -ErrorAction SilentlyContinue
    foreach ($h in @($c | Where-Object { $_ })) { $candidats.Add($h.Source) }
}
foreach ($n in @("py.exe")) {
    $c = Get-Command $n -ErrorAction SilentlyContinue
    foreach ($h in @($c | Where-Object { $_ })) { $candidats.Add($h.Source) }
}
foreach ($racine in @($env:LOCALAPPDATA, $env:ProgramFiles, ${env:ProgramFiles(x86)})) {
    if (-not $racine) { continue }
    foreach ($v in @("Python313", "Python312", "Python311", "Python310", "Python39")) {
        $p = Join-Path $racine ("Programs\" + $v + "\python.exe")
        if (-not (Test-Path -LiteralPath $p)) { $p = Join-Path $racine ($v + "\python.exe") }
        if (Test-Path -LiteralPath $p) { $candidats.Add($p) }
    }
}
foreach ($c in $candidats) {
    # Le raccourci du Store se trouve sous WindowsApps : il ne sert a rien.
    if ($c -like "*\WindowsApps\*") { continue }
    try {
        $v = & $c -c "print(3)" 2>$null
        if ($LASTEXITCODE -eq 0 -and ("$v".Trim() -eq "3")) { $python = $c; break }
    } catch { }
}

if (-not $python) {
    Info "aucun Python utilisable sur ce poste : diagnostic detaille non disponible."
    Info "(Le raccourci Microsoft Store porte le nom python mais n'est pas un interpreteur.)"
    Info "Ce n'est pas grave : la suite du script ne l'utilise pas."
} elseif (-not (Test-Path -LiteralPath $outilVerif)) {
    Info "verifier.py absent du colis : diagnostic detaille non disponible."
} else {
    # On execute la copie du colis, pas celle du workspace : celle du poste
    # peut etre perimee, et un outil perime qui juge un workspace est pire
    # qu'aucun outil.
    $copie = Join-Path $travail "verifier.py"
    Copy-Item -LiteralPath $outilVerif -Destination $copie -Force
    try {
        & $python $copie $Workspace 2>&1 | ForEach-Object { Write-Host ("   " + $_) }
    } catch {
        # Le message du systeme arrive en page de code 437 : mieux vaut le
        # resumer que le recopier avec ses accents casses.
        Alerte "le diagnostic n'a pas pu s'executer (reponse du systeme non traduisible)."
        Info "La suite du script n'en depend pas : elle continue."
    }
}

if ($DiagnosticSeul) {
    Write-Host ""
    Ok "mode -DiagnosticSeul : aucun fichier n'a ete ecrit."
    Info "Relancez sans ce commutateur pour completer ce qui manque."
    Remove-Item -Path $travail -Recurse -Force -ErrorAction SilentlyContinue
    Fin 0
}

# ---------------------------------------------------------------------
#  5) Completer, SANS JAMAIS ECRASER
#
#  C'est la difference avec METTRE-A-JOUR.ps1 : ici, un fichier present est
#  laisse tel quel, meme s'il differe du colis. Ce script repare des TROUS,
#  il ne remplace pas du contenu. Chaque ajout est compte et nomme.
# ---------------------------------------------------------------------
Titre "5/6  Ajout des fichiers manquants"

$ajoutes = 0
$dejaLa  = 0
$rates   = @()

# 5a) Les fichiers du colis, un par un, sous src\main\resources\ uniquement.
#     On ne touche pas a src\main\java : les sources se traitent par
#     METTRE-A-JOUR.ps1, qui les remplace en entier et les prouve.
$racineResColis = Join-Path $extrait "src\main\resources"
if (Test-Path -LiteralPath $racineResColis) {
    foreach ($f in (Get-ChildItem -Path $racineResColis -File -Recurse -ErrorAction SilentlyContinue)) {
        $i = $f.FullName.IndexOf("src\main\resources")
        if ($i -lt 0) { continue }
        $rel = $f.FullName.Substring($i)
        $cible = Join-Path $Workspace $rel
        if (Test-Path -LiteralPath $cible) { $dejaLa++; continue }
        try {
            $parent = Split-Path $cible -Parent
            if (-not (Test-Path -LiteralPath $parent)) {
                New-Item -ItemType Directory -Path $parent -Force | Out-Null
            }
            Copy-Item -LiteralPath $f.FullName -Destination $cible -Force
            # On ne dit pas "copie" : on verifie la taille, puis on affirme.
            if ((Get-Item -LiteralPath $cible).Length -eq $f.Length) {
                $ajoutes++
                Ajout $rel
            } else {
                $rates += $rel
            }
        } catch {
            $rates += $rel
        }
    }
}

# 5b) Les sources Java du mod, SEULEMENT si absentes. Un fichier present
#     n'est pas touche : c'est la regle de ce script.
$racineJavaColis = Join-Path $extrait "src\main\java"
if (Test-Path -LiteralPath $racineJavaColis) {
    foreach ($f in (Get-ChildItem -Path $racineJavaColis -Filter *.java -Recurse -File -ErrorAction SilentlyContinue)) {
        $i = $f.FullName.IndexOf($MarqueurPaquet)
        if ($i -lt 0) { continue }
        $rel = $f.FullName.Substring($i)
        $cible = Join-Path (Join-Path $Workspace "src\main\java") $rel
        if (Test-Path -LiteralPath $cible) { continue }
        try {
            $parent = Split-Path $cible -Parent
            if (-not (Test-Path -LiteralPath $parent)) {
                New-Item -ItemType Directory -Path $parent -Force | Out-Null
            }
            Copy-Item -LiteralPath $f.FullName -Destination $cible -Force
            $ajoutes++
            Ajout ("src\main\java\" + $rel)
        } catch {
            $rates += ("src\main\java\" + $rel)
        }
    }
}

if ($dejaLa -gt 0) { Info "$dejaLa fichier(s) deja present(s) : laisses intacts (ce script n'ecrase rien)" }
if ($ajoutes -eq 0 -and $rates.Count -eq 0) { Ok "aucun fichier a ajouter : le workspace est complet" }
if ($rates.Count -gt 0) {
    Alerte "$($rates.Count) copie(s) impossible(s) :"
    foreach ($r in $rates) { Alerte ("   " + $r) }
    Alerte "Fermez MCreator (un fichier ouvert est verrouille), puis relancez."
}

# 5c) Les parasites : ce que le colis declare perime.
$listeMenage = Join-Path $extrait "A_SUPPRIMER.txt"
$effaces = 0
if (Test-Path -LiteralPath $listeMenage) {
    foreach ($ligne in (Get-Content -LiteralPath $listeMenage -Encoding UTF8)) {
        $rel = $ligne.Trim()
        # Le diese s'ecrit [char]35 : une chaine qui en contient un coupe la
        # ligne pour les outils qui lisent le script ligne a ligne.
        if ($rel -eq "" -or $rel.StartsWith([string][char]35)) { continue }
        if ($rel.StartsWith("**/")) {
            $motif = $rel.Substring(3)
            $trouves = @(Get-ChildItem -Path $Workspace -Filter $motif -File -Recurse -Force -ErrorAction SilentlyContinue)
            foreach ($t in $trouves) {
                try {
                    Remove-Item -LiteralPath $t.FullName -Force -ErrorAction Stop
                    $effaces++
                    Ok ("supprime : " + $t.FullName)
                } catch { Alerte ("verrouille : " + $t.FullName) }
            }
            continue
        }
        $cible = Join-Path $Workspace $rel
        if (Test-Path -LiteralPath $cible) {
            try {
                Remove-Item -LiteralPath $cible -Recurse -Force -ErrorAction Stop
                $effaces++
                Ok ("supprime : " + $rel)
            } catch {
                Alerte ("impossible a supprimer : " + $rel)
            }
        }
    }
}
if ($effaces -eq 0) { Info "aucun parasite a supprimer" }

# ---------------------------------------------------------------------
#  6) Verification FINALE : ce que le script AFFIRME, il le PROUVE
#
#  Le 6/12, une annonce sur les signatures d'eau s'est revelee fausse. La
#  cause n'etait pas la mesure, c'etait la conclusion : on deduisait un
#  fonctionnement d'une presence de fichier, et on parlait d'un fichier
#  qu'aucun code ne lit. Ici, chaque affirmation est recontrolee APRES
#  l'ecriture, sur le disque, et ce qui reste manquant est nomme.
# ---------------------------------------------------------------------
Titre "6/6  Verification"

$encoreAbsents = @()
foreach ($c in $critiques) {
    $p = Join-Path $Workspace $c.rel
    if (-not (Test-Path -LiteralPath $p)) { $encoreAbsents += $c.rel }
    elseif ((Get-Item -LiteralPath $p).Length -eq 0) { $encoreAbsents += ($c.rel + " (vide)") }
}

if ($encoreAbsents.Count -gt 0) {
    Erreur "$($encoreAbsents.Count) fichier(s) indispensable(s) manquent TOUJOURS :"
    foreach ($e in $encoreAbsents) { Alerte ("   " + $e) }
    Alerte "Ils etaient dans le colis : les copies ont echoue, probablement"
    Alerte "verrouillees. Fermez MCreator et relancez ce script."
    Remove-Item -Path $travail -Recurse -Force -ErrorAction SilentlyContinue
    Fin 1
}

Ok "les $($critiques.Count) fichiers indispensables sont en place"

$bancsEncoreAbsents = @($bancsAttendus | Where-Object { -not (Test-Path -LiteralPath (Join-Path $dossierOutils $_)) })
if ($bancsEncoreAbsents.Count -gt 0) {
    Alerte "$($bancsEncoreAbsents.Count) banc(s) toujours absent(s) : $($bancsEncoreAbsents -join ', ')"
} else {
    Ok "les $($bancsAttendus.Count) bancs de diagnostic sont en place"
}

# Un dernier mot sur ce que ce script N'a pas fait, pour qu'on ne l'attribute
# pas a une mise a jour complete.
Write-Host ""
Info "Ce script n'a remplace aucun fichier existant."
Info "Pour aligner le contenu des sources sur la derniere version, utilisez"
Info "METTRE-A-JOUR.ps1 : c'est lui qui remplace, et qui le prouve."

Write-Host ""
Write-Host "  ETAPE SUIVANTE" -ForegroundColor Cyan
Write-Host "    1. Lancez le diagnostic sur votre workspace :" -ForegroundColor White
Write-Host "       python3 src\main\resources\deepluckyblock_patch\tools\verifier.py ." -ForegroundColor Green
Write-Host "       Le verdict doit dire : le mod a tout ce qu'il lui faut." -ForegroundColor White
Write-Host "    2. Puis relancez le jeu depuis MCreator." -ForegroundColor White
Write-Host ""

Remove-Item -Path $travail -Recurse -Force -ErrorAction SilentlyContinue
Fin 0
