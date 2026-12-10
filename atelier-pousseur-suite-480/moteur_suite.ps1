# moteur_suite.ps1 — TRIADE : le moteur de publication Zenodo — LA SUITE (les trois
# mintings restants de la vague 30, à la commande du maître du 01/12/2026 au soir :
# « je peux interrompre le pousseur en cours si tu me fais un autre pack pousseur avec
# les kits restants à pousser »).
#   1. ÉDITION v0.34.0 — le concept 24367343 par newversion du record 24545339
#      (v0.31.0) ; le BROUILLON VIVANT du pousseur v0340 (24694311) est RETROUVÉ
#      et REPRIS automatiquement (la relecture du brouillon du parent) : ses pièces
#      conformes sont sautées, la publication suit. L'ancien pousseur peut être
#      interrompu sans perte — les brouillons vivent au bord.
#   2. TRIADE-TRAIN v1.1.0 — le concept 24495491 (LE CORRECTIF de l'Entrée 478 :
#      le concept du TRAIN, jamais celui du corpus) par newversion du record
#      24495492 (v1.0.0) ; les métadonnées LUES de lot-train-v110/zenodo-metadata-
#      train-v1.1.0.json (aucune transcription à la main).
#   3. KIT DÉVELOPPEUR v1.4.0 — le concept 24457514 par newversion du record
#      24499840 (v1.3.0) ; les métadonnées LUES de lot-kitdev-v140/zenodo-metadata-
#      kitdev-v1.4.0.json (les outils des six axes de la vague 30).
# La participation v1.3.0 et l'édition v0.35.0 : HORS du lot (à leurs commandes
# propres — jamais un DOI minté sans la commande explicite) ; le corpus v2.1 et la
# participation v1.2.0 : INCHANGÉS, non republiés (la doctrine : aucune version
# creuse). Le jeton est lu du fichier token-zenodo.txt POSÉ PAR LE MAÎTRE à côté
# du moteur — jamais copié par le labo, jamais affiché, jamais écrit ailleurs.
# Portage du moteur_zenodo.ps1 ÉDITION g (l'éprouvé du 26/11 — la voie des quatre
# formes de creators, l'idempotence entière, les reprises 5xx, TLS 1.2) trait pour
# trait : newversion -> fichiers -> metadonnees -> PUBLISH -> verification md5.
# DEUX durcissements propres à la suite :
#   1. LE NETTOYAGE : toute pièce du brouillon HORS du lot (l'ancienne pièce du
#      parent — la voie du navigateur dit « Retirer l'ancien fichier ») est
#      retirée avant publication ;
#   2. les métadonnées train/kitdev sont LUES des json du lot (la source unique).
# La garde UTC est COMMUNE aux trois flux (publication_date 2026-12-01) : lancé
# avant 01:00 Paris, le moteur attend minuit UTC puis enchaîne les trois la même
# minute ; après, tout passe d'emblée. Idempotent ENTIÈREMENT : interrompu ?
# RELANCE — le brouillon vivant est repris, les pièces conformes sautées, une
# version déjà publiée sautée (DEJA).
# usage : powershell -NoProfile -ExecutionPolicy Bypass -File moteur_suite.ps1 [-DryRun]
#         [-BrouillonEdition <id>] [-BrouillonTrain <id>] [-BrouillonKitdev <id>]

param(
    [string]$LotEditionDir = (Join-Path $PSScriptRoot 'lot-edition-v0340'),
    [string]$LotTrainDir   = (Join-Path $PSScriptRoot 'lot-train-v110'),
    [string]$LotKitdevDir  = (Join-Path $PSScriptRoot 'lot-kitdev-v140'),
    [string]$TokenFile     = (Join-Path $PSScriptRoot 'token-zenodo.txt'),
    [string]$Journal       = (Join-Path $PSScriptRoot 'PUSHER-SUITE-JOURNAL.log'),
    [int]$BrouillonEdition = 0,
    [int]$BrouillonTrain   = 0,
    [int]$BrouillonKitdev  = 0,
    [switch]$DryRun
)

$Api = 'https://zenodo.org/api'
$DatePub = '2026-12-01'
try { [Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12 } catch {}
$ProgressPreference = 'SilentlyContinue'

# ---------------------------------------------------------------- le journal
function Ecrire([string]$Ligne) {
    Write-Host $Ligne
    try { Add-Content -LiteralPath $Journal -Value $Ligne -Encoding UTF8 } catch {}
}

# l echappement JSON deterministe (le correctif f du moteur g) : backslash,
# guillemet, les 32 controles ET le non-ASCII (echappe en \uXXXX minuscule, la
# forme meme de json.dumps cote patron python) — le corps part en ASCII PUR.
function Json-Texte { param([string]$Texte)
    if ($null -eq $Texte) { $Texte = '' }
    $sb = New-Object System.Text.StringBuilder
    foreach ($ch in $Texte.ToCharArray()) {
        $code = [int]$ch
        if ($ch -eq '\') { [void]$sb.Append('\\') }
        elseif ($ch -eq '"') { [void]$sb.Append('\"') }
        elseif ($code -lt 32) { [void]$sb.Append(('\u{0:x4}' -f $code)) }
        elseif ($code -gt 126) { [void]$sb.Append(('\u{0:x4}' -f $code)) }
        else { [void]$sb.Append($ch) }
    }
    return '"' + $sb.ToString() + '"'
}

# les mots EXACTS du bord : sous 5.1 comme sous 7, Invoke-RestMethod pose le
# corps JSON du refus dans ErrorDetails.Message — on le lit D ABORD.
function Corps-Erreur { param($Erreur)
    $corps = ''
    try { if ($Erreur.ErrorDetails -and $Erreur.ErrorDetails.Message) { $corps = [string]$Erreur.ErrorDetails.Message } } catch {}
    if (-not $corps) {
        try {
            $rep = $Erreur.Exception.Response
            if ($rep -and $rep.GetResponseStream) {
                $sr = New-Object System.IO.StreamReader($rep.GetResponseStream())
                $corps = $sr.ReadToEnd()
            } elseif ($rep -and $rep.Content) {
                $corps = $rep.Content.ReadAsStringAsync().Result
            }
        } catch {}
    }
    if (-not $corps) { $corps = [string]$Erreur.Exception.Message }
    return $corps
}

# le CORPS BRUT du bord : Invoke-RestMethod deserialise et perd la forme — la
# verification de forme se fait sur le BRUT, sans deserialisation.
function Corps-Bord { param([string]$Uri)
    try {
        $p = @{ Uri = $Uri; Method = 'Get'; TimeoutSec = 300; UseBasicParsing = $true
                Headers = @{ Authorization = "Bearer $Jeton" } }
        $r = Invoke-WebRequest @p
        return @{ Code = [int]$r.StatusCode; Brut = [string]$r.Content }
    } catch {
        $code = $null
        try { $code = [int]$_.Exception.Response.StatusCode } catch {}
        return @{ Code = $code; Brut = (Corps-Erreur $_) }
    }
}

# l ETAT du champ creators au bord — lu sur le BRUT du brouillon :
#   tableau-vivant   : "creators": [ … ] non vide, une entree porte name ou
#                      person_or_org — LA SEULE ETAT QUI AUTORISE LE PUBLISH ;
#   tableau-vide      : "creators": [] ; tableau-muet : des entrees vides ;
#   objet / null / absent : les formes que le bord ne tient pas.
function Etat-Creators { param([string]$Brut)
    if (-not $Brut) { return 'absent' }
    if ($Brut -match '"creators"\s*:\s*\[\s*\]') { return 'tableau-vide' }
    $m = [regex]::Match($Brut, '"creators"\s*:\s*\[(.*?)\]',
        [System.Text.RegularExpressions.RegexOptions]::Singleline)
    if ($m.Success) {
        $zone = $m.Groups[1].Value
        if ($zone -match '"name"\s*:' -or $zone -match '"person_or_org"\s*:') { return 'tableau-vivant' }
        return 'tableau-muet'
    }
    if ($Brut -match '"creators"\s*:\s*\{') { return 'objet' }
    if ($Brut -match '"creators"\s*:\s*null') { return 'null' }
    return 'absent'
}

# ------------------------------------------- l'appel au bord (reprises 5xx)
function Invoke-Zenodo {
    param([string]$Methode, [string]$Uri, [string]$CorpsJson, [string]$Fichier,
          [int]$Essais = 6)
    for ($i = 1; $i -le $Essais; $i++) {
        try {
            $p = @{ Uri = $Uri; Method = $Methode; TimeoutSec = 1800
                    Headers = @{ Authorization = "Bearer $Jeton" } }
            if ($CorpsJson) { $p['ContentType'] = 'application/json';   $p['Body'] = [System.Text.Encoding]::UTF8.GetBytes($CorpsJson) }
            if ($Fichier)   { $p['ContentType'] = 'application/octet-stream'; $p['InFile'] = $Fichier }
            $d = Invoke-RestMethod @p
            return @{ Code = 200; Donnees = $d }
        } catch {
            $code = $null; $corps = ''
            try { $code = [int]$_.Exception.Response.StatusCode } catch {}
            $corps = Corps-Erreur $_
            if ($corps.Length -gt 600) { $corps = $corps.Substring(0, 600) }
            $rajouable = ((-not $code) -or ($code -in 500, 502, 503, 504))
            if ($rajouable -and $i -lt $Essais) {
                Ecrire "  [reprise] $Methode $Uri — HTTP $code $corps (essai $i/$Essais)"
                Start-Sleep -Seconds (3 * $i)
                continue
            }
            return @{ Code = $code; Corps = $corps }
        }
    }
    return @{ Code = 0; Corps = 'essais épuisés' }
}

# ---------------------- la garde UTC : le bord vit la date UTC, pas la tienne
function Decision-Garde-Utc { param([string]$DatePub, [datetime]$MaintenantUtc)
    if (-not $DatePub) { return $null }
    $aujourdhui = $MaintenantUtc.ToString('yyyy-MM-dd')
    if ($DatePub -le $aujourdhui) { return $null }   # hier ou aujourd hui au bord : passe
    $cible = [datetime]::ParseExact($DatePub, 'yyyy-MM-dd', $null)
    $cible = [datetime]::SpecifyKind($cible, [datetimekind]::Utc)
    $ecart = ($cible - $MaintenantUtc).TotalSeconds
    if ($ecart -gt 93600) {
        return @{ Refus = ("publication_date {0} est a plus d un jour dans le futur UTC ({1}) — corrige la date." -f $DatePub, $aujourdhui) }
    }
    return @{ Cible = $cible; Minutes = [int][math]::Ceiling($ecart / 60.0); AujourdHui = $aujourdhui }
}

function Attendre-Passage-Utc { param([string]$DatePub, [datetime]$MaintenantUtc = [datetime]::UtcNow)
    # la fenetre 23:00-01:00 (Paris) vue de l UTC : publication_date encore
    # «demain» au bord — le PUBLISH rendrait 400. On attend minuit UTC du jour
    # voulu (au plus une heure), puis le PUBLISH passe. Les brouillons vivent.
    $d = Decision-Garde-Utc -DatePub $DatePub -MaintenantUtc $MaintenantUtc
    if (-not $d) { return }
    if ($d.Refus) { throw "garde UTC : $($d.Refus)" }
    Ecrire ("  [garde UTC] le bord vit encore le {0} : publication_date = {1} est DEMAIN au bord — un PUBLISH maintenant serait 400." -f $d.AujourdHui, $DatePub)
    Ecrire ("  [garde UTC] attente de {0} min jusqu a 00:00 UTC ({1} a ton poste) — les brouillons vivent, rien ne se perd." -f $d.Minutes, $d.Cible.ToLocalTime().ToString('HH:mm'))
    while (([datetime]::UtcNow - $d.Cible).TotalSeconds -lt 0) { Start-Sleep -Seconds 20 }
    Ecrire "  [garde UTC] minuit UTC passe — le bord vit le $DatePub : le PUBLISH suit."
}

function Trouve-Entree { param($Donnees, [string]$Nom)
    if (-not $Donnees) { return $null }
    if ($Donnees -is [System.Array]) {
        return @($Donnees) | Where-Object { $_.key -eq $Nom } | Select-Object -First 1
    }
    if ($Donnees.entries) {
        $es = $Donnees.entries
        if ($es -is [System.Array]) {
            return @($es) | Where-Object { $_.key -eq $Nom } | Select-Object -First 1
        }
        # la forme «carte» (nom -> objet) : acces direct, comme le patron python
        $prop = $es.PSObject.Properties[$Nom]
        if ($prop) { return $prop.Value }
    }
    return $null
}

# LES ENTREES de la table des fichiers du brouillon (la forme «carte» ou la
# forme «tableau» — le durcissement du nettoyage exige la liste ENTIERE).
function Les-Entrees { param($Donnees)
    if (-not $Donnees) { return @() }
    if ($Donnees -is [System.Array]) { return @($Donnees) }
    if ($Donnees.entries) {
        $es = $Donnees.entries
        if ($es -is [System.Array]) { return @($es) }
        return @($es.PSObject.Properties | ForEach-Object { $_.Value })
    }
    return @()
}

# ------------------------------------------------------- 0. le journal ouvre
Ecrire ("`n===== {0} — démarrage du moteur SUITE (DryRun = {1}) =====" -f `
    (Get-Date -Format 'yyyy-MM-dd HH:mm:ss'), [bool]$DryRun)

# ------------------------------- 1. le lot : verification byte-byte d'abord
$CheminManifeste = Join-Path $PSScriptRoot 'MANIFESTE-LOT-SUITE.json'
if (-not (Test-Path -LiteralPath $CheminManifeste)) {
    Ecrire 'ROUGE : MANIFESTE-LOT-SUITE.json introuvable à côté du moteur.'
    exit 2
}
$Manifeste = (Get-Content -LiteralPath $CheminManifeste -Raw -Encoding UTF8 | ConvertFrom-Json).lots
$LotsChemins = @{
    'lot-edition-v0340' = $LotEditionDir
    'lot-train-v110'    = $LotTrainDir
    'lot-kitdev-v140'   = $LotKitdevDir
}

Ecrire 'LE LOT — les cinq pièces des trois flux, empreintes vérifiées au manifeste :'
$LotOk = $true
foreach ($lotNom in @('lot-edition-v0340', 'lot-train-v110', 'lot-kitdev-v140')) {
    $dir = $LotsChemins[$lotNom]
    $lotM = $Manifeste.PSObject.Properties[$lotNom].Value
    if (-not $lotM) { Ecrire "  [lot] le manifeste ignore $lotNom"; $LotOk = $false; continue }
    foreach ($prop in $lotM.fichiers.PSObject.Properties) {
        $nom = $prop.Name
        $m = $prop.Value
        $p = Join-Path $dir $nom
        if (-not (Test-Path -LiteralPath $p)) {
            Ecrire "  [lot] MANQUANT : $lotNom\$nom"; $LotOk = $false; continue
        }
        $taille = (Get-Item -LiteralPath $p).Length
        $sha = (Get-FileHash -LiteralPath $p -Algorithm SHA256).Hash.ToLower()
        $bon = ($taille -eq [int64]$m.bytes) -and ($sha -eq $m.sha256)
        $verdict = 'OK'; if (-not $bon) { $verdict = 'ECART!'; $LotOk = $false }
        Ecrire ("  [empreinte] {0}\{1} — {2} o — sha256 {3}… {4}" -f $lotNom, $nom, $taille, $sha.Substring(0, 16), $verdict)
    }
}
if (-not $LotOk) {
    Ecrire 'RESULTAT|edition|ROUGE|lot-ecart|—'
    Ecrire 'RESULTAT|train|ROUGE|lot-ecart|—'
    Ecrire 'RESULTAT|kitdev|ROUGE|lot-ecart|—'
    Ecrire 'ROUGE : le lot diverge du manifeste — RIEN n est envoyé (retélécharge le lot).'
    exit 2
}
Ecrire '  5/5 OK — le lot est byte-byte conforme au manifeste.'

# ----------------------------------------------------------------- 2. le jeton
if (-not (Test-Path -LiteralPath $TokenFile)) { Ecrire 'ROUGE : token-zenodo.txt introuvable.'; exit 2 }
$Jeton = (Get-Content -LiteralPath $TokenFile -Raw).Trim()
if (-not $Jeton) { Ecrire 'ROUGE : token-zenodo.txt est vide.'; exit 2 }
Ecrire '  jeton lu (jamais affiché).'

if ($DryRun) {
    Ecrire 'DRY-RUN : le bord ne sera pas touché. Le plan :'
    Ecrire '  ÉDITION : record 24545339 (concept 10.5281/zenodo.24367343) -> v0.34.0 (trois packs — le brouillon vivant repris)'
    Ecrire '  TRAIN : record 24495492 (concept 10.5281/zenodo.24495491, le CORRECTIF de l Entrée 478) -> v1.1.0 (TRIADE_train_v1.1.0.zip)'
    Ecrire '  KIT DEV : record 24499840 (concept 10.5281/zenodo.24457514) -> v1.4.0 (TRIADE_kit_developpement_v1.4.0.zip)'
    Ecrire '  La participation v1.3.0 et l édition v0.35.0 : HORS du lot (à leurs commandes) ; corpus v2.1 et participation v1.2.0 : INCHANGÉS.'
    Ecrire ('  La garde UTC commune : publication_date {0} — le PUBLISH passe après 01:00 Paris.' -f $DatePub)
    Ecrire 'DRY-RUN TERMINÉ — lot OK.'
    exit 0
}

# --------------------------- 3. le bord repond ? les concepts deja a jour ?
function Version-Concepte { param([int]$Id)
    $r = Invoke-Zenodo -Methode Get -Uri "$Api/records/$Id"
    if ($r.Code -ne 200) { return @{ Code = $r.Code; Corps = $r.Corps } }
    return @{ Code = 200; Version = [string]$r.Donnees.metadata.version }
}

$Cibles = @(
    @{ Nom = 'edition'; Concept = 24367343; Version = 'v0.34.0' }
    @{ Nom = 'train';   Concept = 24495491; Version = 'v1.1.0' }
    @{ Nom = 'kitdev';  Concept = 24457514; Version = 'v1.4.0' }
)
$AFaire = @{}
foreach ($c in $Cibles) {
    $r = Version-Concepte $c.Concept
    if ($r.Code -ne 200) {
        Ecrire ("BLOCAGE|concept {0} : HTTP {1} {2}" -f $c.Concept, $r.Code, $r.Corps)
        if ([string]$r.Code -eq '403') {
            Ecrire '  (le bord refuse ce réseau aussi — attends ou change de réseau ; le retry du bac veille)'
        }
        Ecrire ('RESULTAT|{0}|ROUGE|bord-HTTP-{1}|—' -f $c.Nom, $r.Code)
        exit 3
    }
    if ($r.Version -eq $c.Version) {
        Ecrire "DEJA|$($c.Nom)|$($c.Version) — le concept $($c.Concept) y résout déjà : sauté"
    } else {
        $AFaire[$c.Nom] = $true
        Ecrire ("  [concept {0}] le bord vit {1} — le minting {2} suivra" -f $c.Concept, $r.Version, $c.Version)
    }
}
if ($AFaire.Count -eq 0) {
    Ecrire 'Les trois concepts résolvent déjà aux versions visées — rien à faire.'
    Ecrire 'FIN — VERT (les trois déjà publiés).'
    exit 0
}

# ------------------------------------------------------------- 4. le flux v19
function Publier-Flux {
    param([string]$NomFlux, [int]$Ancien, [int]$BrouillonId, [string]$Titre,
          [string]$Version, [string]$Description, [string[]]$Chemins,
          [string]$TypeRessource)

    Ecrire ("`n=== {0} : {1} -> {2} ===" -f $NomFlux, $Ancien, $Version)

    # 1. le brouillon : newversion, ou reprise d'un brouillon existant
    $brouillon = $null
    if ($BrouillonId -gt 0) {
        $r = Invoke-Zenodo -Methode Get -Uri "$Api/records/$BrouillonId/draft"
        if ($r.Code -eq 200) { $brouillon = $r.Donnees }
        else {
            Ecrire "  [brouillon] GET HTTP $($r.Code) — liens reconstruits (précédent v19)"
            $brouillon = @{ id = $BrouillonId; links = @{
                files   = "$Api/records/$BrouillonId/draft/files"
                self    = "$Api/records/$BrouillonId/draft"
                publish = "$Api/records/$BrouillonId/draft/actions/publish" } }
        }
    } else {
        $r = Invoke-Zenodo -Methode Post -Uri "$Api/records/$Ancien/versions"
        if ($r.Code -in 200, 201) { $brouillon = $r.Donnees }
        else {
            $r2 = Invoke-Zenodo -Methode Get -Uri "$Api/records/$Ancien/draft"
            if ($r2.Code -eq 200) {
                $brouillon = $r2.Donnees
                Ecrire "  [newversion] refusé HTTP $($r.Code) — brouillon existant repris"
            } else {
                Ecrire ('RESULTAT|{0}|ROUGE|newversion-HTTP-{1}|—' -f $NomFlux, $r.Code)
                throw "newversion $Ancien : HTTP $($r.Code) $($r.Corps)"
            }
        }
    }
    Ecrire ("  [newversion] brouillon {0}" -f $brouillon.id)

    # 2. les fichiers — le NETTOYAGE d'abord (le durcissement de la suite) :
    #    toute pièce du brouillon HORS du lot (l'ancienne pièce du parent — la
    #    voie du navigateur dit « Retirer l'ancien fichier ») est retirée.
    $FilesUrl = $brouillon.links.files
    $table = $null
    $r = Invoke-Zenodo -Methode Get -Uri $FilesUrl
    if ($r.Code -eq 200) { $table = $r.Donnees }
    $nomsLot = @($Chemins | ForEach-Object { [System.IO.Path]::GetFileName($_) })
    foreach ($entree in (Les-Entrees $table)) {
        $nomBord = [string]$entree.key
        if (-not $nomBord) { continue }
        if ($nomsLot -contains $nomBord) { continue }
        $r = Invoke-Zenodo -Methode Delete -Uri "$FilesUrl/$nomBord"
        if ($r.Code -notin 200, 201, 204, 404) {
            Ecrire ('RESULTAT|{0}|ROUGE|nettoyage-{1}-HTTP-{2}|—' -f $NomFlux, $nomBord, $r.Code)
            throw "nettoyage $nomBord : HTTP $($r.Code) $($r.Corps)"
        }
        Ecrire ("  [nettoyage] {0} retiré du brouillon (pièce hors du lot — l ancienne du parent)" -f $nomBord)
    }

    # 2 bis. les fichiers du lot — idempotents au bord (le correctif d du moteur
    #    g : la reprise re-deposait les pièces DEJA COMMISES ; une pièce
    #    conforme (md5 du bord == md5 du lot) est SAUTÉE ; une pièce présente
    #    mais divergente est RETIREE puis redéposée ; une pièce absente est
    #    déposée.
    foreach ($chemin in $Chemins) {
        $nom = [System.IO.Path]::GetFileName($chemin)
        $taille = (Get-Item -LiteralPath $chemin).Length
        $attendu = (Get-FileHash -LiteralPath $chemin -Algorithm MD5).Hash.ToLower()
        $entree = $null
        if ($table) { $entree = Trouve-Entree $table $nom }
        if ($entree) {
            $apiMd5 = ([string]$entree.checksum) -replace '^md5:', ''
            $tailleBord = 0
            try { $tailleBord = [int64]$entree.size } catch {}
            if ($apiMd5 -and ($apiMd5.ToLower() -eq $attendu) -and ($tailleBord -eq $taille)) {
                Ecrire ("  [fichier] {0} déjà déposé (md5 conforme) — sauté" -f $nom)
                continue
            }
            # present mais divergent (ou jamais commis) : le retirer d abord
            $r = Invoke-Zenodo -Methode Delete -Uri "$FilesUrl/$nom"
            if ($r.Code -notin 200, 201, 204, 404) {
                Ecrire ('RESULTAT|{0}|ROUGE|retrait-{1}-HTTP-{2}|—' -f $NomFlux, $nom, $r.Code)
                throw "retrait $nom : HTTP $($r.Code) $($r.Corps)"
            }
            $apibref = $apiMd5
            if (-not $apibref) { $apibref = '—' }
            Ecrire ("  [fichier] {0} retiré du brouillon (divergent au bord : {1} o, md5 {2}) — redéposé" -f $nom, $tailleBord, $apibref)
        }
        # le corps EXPLICITE (le correctif e) — le [{"key": nom}] du patron python
        $r = Invoke-Zenodo -Methode Post -Uri $FilesUrl -CorpsJson ('[{"key":' + (Json-Texte $nom) + '}]')
        $entree = $null
        if ($r.Code -in 200, 201) { $entree = Trouve-Entree $r.Donnees $nom }
        if (-not $entree) {
            Ecrire ('RESULTAT|{0}|ROUGE|fichier-{1}-HTTP-{2}|—' -f $NomFlux, $nom, $r.Code)
            throw "fichier $nom : HTTP $($r.Code) $($r.Corps)"
        }
        $r = Invoke-Zenodo -Methode Put -Uri $entree.links.content -Fichier $chemin
        if ($r.Code -notin 200, 201, 202) {
            Ecrire ('RESULTAT|{0}|ROUGE|upload-{1}-HTTP-{2}|—' -f $NomFlux, $nom, $r.Code)
            throw "upload $nom : HTTP $($r.Code) $($r.Corps)"
        }
        $r = Invoke-Zenodo -Methode Post -Uri $entree.links.commit
        if ($r.Code -notin 200, 201) {
            Ecrire ('RESULTAT|{0}|ROUGE|commit-{1}-HTTP-{2}|—' -f $NomFlux, $nom, $r.Code)
            throw "commit $nom : HTTP $($r.Code) $($r.Corps)"
        }
        Ecrire ("  [fichier] {0} déposé ({1} o)" -f $nom, $taille)
    }

    # 3. les métadonnées — LA VOIE DES QUATRE FORMES (le correctif g du moteur
    #    g, l éprouvé du 26/11) : QUATRE formes sont tentées — la porte deposits
    #    (l ancienne décennale DOCUMENTÉE : créateurs [{"name":…}], schéma
    #    legacy), puis trois variantes records — et CHACUNE est VÉRIFIÉE par la
    #    relecture brute du brouillon : la première dont creators vit en tableau
    #    vivant au bord GAGNE. Aucune ne tient : ROUGE, diagnostiques complets,
    #    AUCUN PUBLISH (atomique).
    #    Le type au dépôt : publication-* -> upload_type "publication" +
    #    publication_type ; dataset/software -> upload_type seul.
    $uploadType = $TypeRessource
    $fragType = ''
    if ($TypeRessource -like 'publication-*') {
        $uploadType = 'publication'
        $fragType = ('"publication_type":"' + ($TypeRessource -replace '^publication-', '') + '",')
    }
    $corpsRecords = [string]::Join('', @(
        '{"metadata":{'
        ('"title":' + (Json-Texte $Titre) + ',')
        ('"version":' + (Json-Texte $Version) + ',')
        ('"description":' + (Json-Texte $Description) + ',')
        '__CREATORS__'
        '"license":{"id":"busl-1.1"},'
        ('"resource_type":{"id":"' + $TypeRessource + '"},')
        ('"publication_date":' + (Json-Texte $DatePub) + ',')
        '"publisher":"Zenodo"'
        '}}'
    ))
    $corpsDeposits = [string]::Join('', @(
        '{"metadata":{'
        ('"title":' + (Json-Texte $Titre) + ',')
        ('"upload_type":"' + $uploadType + '",')
        $fragType
        ('"description":' + (Json-Texte $Description) + ',')
        '"creators":[{"name":"Lopez, Alexis"}],'
        '"license":"busl-1.1",'
        ('"publication_date":' + (Json-Texte $DatePub) + ',')
        ('"version":' + (Json-Texte $Version) + ',')
        '"access_right":"open"'
        '}}'
    ))
    $formes = @(
        @{ porte = 'deposits'; nom = 'porte-legacy'; corps = $corpsDeposits
           uri = "$Api/deposit/depositions/$($brouillon.id)" },
        @{ porte = 'records'; nom = 'person_or_org-structure'; corps = $null
           uri = $brouillon.links.self },
        @{ porte = 'records'; nom = 'person_or_org-nom'; corps = $null
           uri = $brouillon.links.self },
        @{ porte = 'records'; nom = 'echo-du-dump'; corps = $null
           uri = $brouillon.links.self }
    )
    $formes[1].corps = $corpsRecords.Replace('__CREATORS__',
        '"creators":[{"person_or_org":{"type":"personal","family_name":"Lopez","given_name":"Alexis"}}],')
    $formes[2].corps = $corpsRecords.Replace('__CREATORS__',
        '"creators":[{"person_or_org":{"name":"Lopez, Alexis"}}],')
    $formes[3].corps = $corpsRecords.Replace('__CREATORS__',
        '"creators":[{"name":"Lopez, Alexis","affiliation":null}],')

    $formeGagnante = $null
    foreach ($forme in $formes) {
        $r = Invoke-Zenodo -Methode Put -Uri $forme.uri -CorpsJson $forme.corps
        # la relecture tranche (pas le code du PUT : un 500 peut PERSISTER la
        # valeur, un 200 peut ne rien tenir) : le brouillon relu en brut,
        # creators en tableau vivant ?
        $rb = Corps-Bord -Uri "$Api/records/$($brouillon.id)/draft"
        $etat = 'illisible'
        if ($rb.Code -eq 200) { $etat = Etat-Creators $rb.Brut }
        if ($etat -eq 'tableau-vivant') {
            $formeGagnante = ('{0}/{1}' -f $forme.porte, $forme.nom)
            $ver = '?'
            try { if ($rb.Brut -match '"version"\s*:\s*"([^"]*)"') { $ver = $Matches[1] } } catch {}
            Ecrire ("  [metadata] posées — creators VIVANT au bord (forme {0}, PUT HTTP {1})" -f $forme.nom, $r.Code)
            Ecrire ("  [lecture] brouillon relu — version {0} ; creators : tableau-vivant au bord" -f $ver)
            break
        }
        Ecrire ("  [metadata] forme {0} : PUT HTTP {1}, creators {2} au bord — forme suivante" -f $forme.nom, $r.Code, $etat)
    }
    if (-not $formeGagnante) {
        Ecrire ('RESULTAT|{0}|ROUGE|creators-non-posables|—' -f $NomFlux)
        # le diagnostic complet : les métadonnées ENTIÈRES que le bord tient,
        # par les DEUX portes — 1600 caractères chacune.
        try {
            $rd = Corps-Bord -Uri "$Api/records/$($brouillon.id)/draft"
            if ($rd.Code -eq 200 -and $rd.Brut) {
                $ext = $rd.Brut
                $di = $ext.IndexOf('"metadata"')
                if ($di -ge 0) { $ext = $ext.Substring($di) }
                if ($ext.Length -gt 1600) { $ext = $ext.Substring(0, 1600) }
                Ecrire "  [diagnostic] le brouillon relu (brut, depuis metadata) : $ext"
            } else {
                Ecrire ('  [diagnostic] le brouillon relu : HTTP {0}' -f $rd.Code)
            }
        } catch {}
        try {
            $rl = Corps-Bord -Uri "$Api/deposit/depositions/$($brouillon.id)"
            if ($rl.Code -eq 200 -and $rl.Brut) {
                $extl = $rl.Brut
                $dj = $extl.IndexOf('"metadata"')
                if ($dj -ge 0) { $extl = $extl.Substring($dj) }
                if ($extl.Length -gt 1600) { $extl = $extl.Substring(0, 1600) }
                Ecrire "  [diagnostic] la vue deposits (l'ancienne porte), depuis metadata : $extl"
            } else {
                Ecrire ('  [diagnostic] la vue deposits (l ancienne porte) : HTTP {0}' -f $rl.Code)
            }
        } catch {}
        throw 'metadata : aucune des quatre formes n a tenu creators au bord — PUBLISH non tenté (atomique)'
    }

    # 4. PUBLISH — la garde UTC d abord (le bord vit la date UTC et refuse une
    #    publication_date encore «demain»). Aucun publish partiel : les fichiers
    #    sont deja verifies et engages.
    Attendre-Passage-Utc -DatePub $DatePub
    $r = Invoke-Zenodo -Methode Post -Uri $brouillon.links.publish
    if ($r.Code -notin 200, 201, 202) {
        Ecrire ('RESULTAT|{0}|ROUGE|PUBLISH-HTTP-{1}|—' -f $NomFlux, $r.Code)
        try {
            $rd = Corps-Bord -Uri "$Api/records/$($brouillon.id)/draft"
            if ($rd.Code -eq 200 -and $rd.Brut) {
                $ext = $rd.Brut
                $di = $ext.IndexOf('"metadata"')
                if ($di -ge 0) { $ext = $ext.Substring($di) }
                if ($ext.Length -gt 1600) { $ext = $ext.Substring(0, 1600) }
                Ecrire "  [diagnostic] le brouillon relu (brut, depuis metadata) : $ext"
            } else {
                Ecrire ('  [diagnostic] le brouillon relu : HTTP {0}' -f $rd.Code)
            }
        } catch {}
        try {
            $rl = Corps-Bord -Uri "$Api/deposit/depositions/$($brouillon.id)"
            if ($rl.Code -eq 200 -and $rl.Brut) {
                $extl = $rl.Brut
                $dj = $extl.IndexOf('"metadata"')
                if ($dj -ge 0) { $extl = $extl.Substring($dj) }
                if ($extl.Length -gt 1600) { $extl = $extl.Substring(0, 1600) }
                Ecrire "  [diagnostic] la vue deposits (l ancienne porte), depuis metadata : $extl"
            } else {
                Ecrire ('  [diagnostic] la vue deposits (l ancienne porte) : HTTP {0}' -f $rl.Code)
            }
        } catch {}
        throw "PUBLISH : HTTP $($r.Code) $($r.Corps)"
    }
    $rid = $r.Donnees.id
    $doi = $r.Donnees.doi
    if (-not $doi) { try { $doi = $r.Donnees.pids.doi.identifier } catch {} }
    Ecrire "  [PUBLISH] record $rid — DOI $doi"

    # 5. la vérification md5 au bord authentifié
    Start-Sleep -Seconds 2
    $r = Invoke-Zenodo -Methode Get -Uri "$Api/records/$rid"
    $ecarts = @()
    if ($r.Code -ne 200) { $ecarts += ('HTTP-' + $r.Code) }
    else {
        foreach ($chemin in $Chemins) {
            $nom = [System.IO.Path]::GetFileName($chemin)
            $attendu = (Get-FileHash -LiteralPath $chemin -Algorithm MD5).Hash.ToLower()
            $ent = $null
            if ($r.Donnees.files -and $r.Donnees.files.entries) { $ent = Trouve-Entree $r.Donnees.files $nom }
            if (-not $ent) { $ecarts += $nom; continue }
            $apiMd5 = ([string]$ent.checksum) -replace '^md5:', ''
            if ($apiMd5 -and ($apiMd5.ToLower() -ne $attendu)) { $ecarts += $nom }
        }
    }
    if ($ecarts.Count -eq 0) {
        Ecrire ('RESULTAT|{0}|VERT|{1}|{2}' -f $NomFlux, $doi, $rid)
        Ecrire '  [vérification] VERT — les md5 du bord == le lot, pièce à pièce'
        return @{ Record = $rid; Doi = $doi }
    } else {
        Ecrire ('RESULTAT|{0}|ROUGE|md5-ecarts-{1}|{2}' -f $NomFlux, ($ecarts -join ','), $rid)
        Ecrire "  [vérification] ROUGE — écarts : $($ecarts -join ', ')"
        return $null
    }
}

# ---------------------------------------------------- les trois flux visés
$TitreEdition = 'TRIADE: Enabling LLM Agents to Write Native Code by Hand Under Signed-Intent Governance (Academic Edition v0.34.0) — manuscript, data tables, complete sources and verification evidence'

$DescriptionEdition = @'
<p><strong>TRIADE v0.34.0 — the training-chain edition (wave 29 + the lived training era, 1 December 2026).</strong> No measured value changed. The five pieces of this edition: the manuscript v0.33.0, the specification v0.15.18 and the Book v1.17 reconducted byte for byte; the proofs and the presentation regenerated — they carry the integral gap since v0.33.1, read verbatim from the reports: the six wave-29 ateliers (CIB-VOL-SESSION held at 1,263.7 µs — the margin ×791; CIB-AES-512 missed at 3.66× the C port; the mathematical second family lived 128/128), the Colab campaign ateliers v100→v105 and the 105 baseline (edit 17/18, median 43, n=18; add 14/18; family 64/128 — MD5 T 64/64; the canary refused), the training kit v1063 and the thirteen T4 terrains (the 16 GB budget held at 12.8–13.3 GB), the first model trained with TRIADE (the SFT→DPO run v1066 on the corpus v2.1, the audited fusion, the GGUF), the POST battery holding the exact PRE line, the frozen plan v107 and the RLVR judge-loop runs v107/v108/v109 — edit 18/18 held (the line grows), the completion median 41.5 the finest of the four (n=18); CIB-ADD-STRUC missed at 14/18 (the four pointers named — the targeting does not reach the eval); CIB-EDIT-AMORTI missed at 426.6 against ≤ 150 (the ~381 prompt floor named structural); family MD5 T 64/64 held; the canary refused fail-closed; a missed target remains missed, never dressed — and the public Hugging Face repos v1 and v2 with the pieces recouped byte for byte at the public border, plus the training pack TRIADE-TRAIN v1.1.0 assembled (its own minting awaiting its command). The complete pack carries the integral trace since v0.33.1 (1,516 entries). The generation gate ran zero red (V1..V7 + thirty-two classes; twenty-three mutations refused) and the RFC 3161 witness of this edition is anchored (freetsa.org).</p>
'@

$TrainMeta = Get-Content -LiteralPath (Join-Path $LotTrainDir 'zenodo-metadata-train-v1.1.0.json') -Raw -Encoding UTF8 | ConvertFrom-Json
$KitdevMeta = Get-Content -LiteralPath (Join-Path $LotKitdevDir 'zenodo-metadata-kitdev-v1.4.0.json') -Raw -Encoding UTF8 | ConvertFrom-Json

# ------------------------------------------------------------------ le geste
$sortie = @{}
if ($AFaire['edition']) {
    $f = @((Join-Path $LotEditionDir 'TRIADE_soumission_v0.34.0.zip'),
           (Join-Path $LotEditionDir 'TRIADE_presentation_v0340.zip'),
           (Join-Path $LotEditionDir 'TRIADE_complet_v0.34.0.zip'))
    try {
        $sortie['edition'] = Publier-Flux -NomFlux 'edition' -Ancien 24545339 `
            -BrouillonId $BrouillonEdition -Titre $TitreEdition -Version 'v0.34.0' `
            -Description $DescriptionEdition -Chemins $f `
            -TypeRessource 'publication-article'
    } catch { Ecrire "  ROUGE — $($_.Exception.Message)"; $sortie['edition'] = $null }
} else { Ecrire '  (édition déjà publiée — sautée)' }

if ($AFaire['train']) {
    $f = @((Join-Path $LotTrainDir 'TRIADE_train_v1.1.0.zip'))
    try {
        $sortie['train'] = Publier-Flux -NomFlux 'train' -Ancien 24495492 `
            -BrouillonId $BrouillonTrain -Titre ([string]$TrainMeta.titre) `
            -Version ([string]$TrainMeta.version) `
            -Description ([string]$TrainMeta.description) -Chemins $f `
            -TypeRessource 'dataset'
    } catch { Ecrire "  ROUGE — $($_.Exception.Message)"; $sortie['train'] = $null }
} else { Ecrire '  (train déjà publié — sauté)' }

if ($AFaire['kitdev']) {
    $f = @((Join-Path $LotKitdevDir 'TRIADE_kit_developpement_v1.4.0.zip'))
    try {
        $sortie['kitdev'] = Publier-Flux -NomFlux 'kitdev' -Ancien 24499840 `
            -BrouillonId $BrouillonKitdev -Titre ([string]$KitdevMeta.titre) `
            -Version ([string]$KitdevMeta.version) `
            -Description ([string]$KitdevMeta.description) -Chemins $f `
            -TypeRessource 'software'
    } catch { Ecrire "  ROUGE — $($_.Exception.Message)"; $sortie['kitdev'] = $null }
} else { Ecrire '  (kit dev déjà publié — sauté)' }

Ecrire ("===== {0} — fin du moteur =====" -f (Get-Date -Format 'HH:mm:ss'))
$echecs = @($sortie.Keys | Where-Object { -not $sortie[$_] })
if ($echecs.Count -gt 0) {
    Ecrire ("FIN — échecs : {0}. Relance sûre : le moteur est idempotent (brouillon repris, publié sauté)." -f ($echecs -join ', '))
    exit 1
}
Ecrire 'FIN — VERT. Dis-le au bac : la chaîne complète suivra (DEPOTS.jsonl, livrables du coffre, ARCHIVE, miroirs, worklog) — et la campagne cross-famille 18×2 attend la session neuve (le quota rendu).'
exit 0
