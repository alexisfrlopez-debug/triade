# gui_rl.ps1 — TRIADE : le pousseur RL Zenodo 1-clic (interface Windows Forms).
# Un clic sur le bouton vert lance moteur_rl.ps1 (le moteur éprouvé reconduit :
# la voie des quatre formes de creators, l'idempotence entière, le nettoyage,
# le parent résolu au bord) ; le journal est suivi en direct ; le jeton est lu
# de token-zenodo.txt par le moteur (jamais affiché).
param(
    [string]$LotRlDir  = (Join-Path $PSScriptRoot 'lot-rl-v120'),
    [string]$TokenFile = (Join-Path $PSScriptRoot 'token-zenodo.txt'),
    [string]$Journal   = (Join-Path $PSScriptRoot 'PUSHER-RL-V120-JOURNAL.log')
)
Add-Type -AssemblyName System.Windows.Forms
Add-Type -AssemblyName System.Drawing

$Moteur = Join-Path $PSScriptRoot 'moteur_rl.ps1'
$BleuNuit  = [System.Drawing.Color]::FromArgb(20, 33, 61)
$Vert      = [System.Drawing.Color]::FromArgb(0, 120, 60)
$Rouge     = [System.Drawing.Color]::FromArgb(178, 34, 34)
$GrisFonce = [System.Drawing.Color]::FromArgb(70, 70, 70)

$form = New-Object System.Windows.Forms.Form
$form.Text = 'TRIADE — Pousseur RL Zenodo (1 clic) — TRIADE-TRAIN v1.2.0 (le run RL-v1)'
$form.Size = New-Object System.Drawing.Size(960, 745)
$form.StartPosition = 'CenterScreen'
$form.FormBorderStyle = 'FixedSingle'
$form.MaximizeBox = $false
$form.BackColor = [System.Drawing.Color]::FromArgb(250, 250, 246)

function Nouv-Etiquette {
    param([string]$Texte, [int]$X, [int]$Y, [int]$Largeur, [int]$Hauteur, [float]$Taille,
          [switch]$Gras, $Couleur)
    $etq = New-Object System.Windows.Forms.Label
    $etq.Text = $Texte
    $etq.Location = New-Object System.Drawing.Point($X, $Y)
    $etq.Size = New-Object System.Drawing.Size($Largeur, $Hauteur)
    $st = [System.Drawing.FontStyle]::Regular
    if ($Gras) { $st = [System.Drawing.FontStyle]::Bold }
    $etq.Font = New-Object System.Drawing.Font('Segoe UI', $Taille, $st)
    $etq.ForeColor = $Couleur
    $form.Controls.Add($etq)
    return $etq
}

[void](Nouv-Etiquette 'PUBLIER TRIADE-TRAIN v1.2.0 — LE MINTING DU RUN RL-v1, LE GESTE À UN CLIC' 15 12 920 26 14 -Gras $BleuNuit)
[void](Nouv-Etiquette 'Le lot pousse : le run RL-v1 vécu — l''adapter LoRA (r16/α32, 224 tenseurs) · les évals avant 0/18 / après 16/18 au plan gelé (la cible pré-enregistrée ≥ 15/18 REMPLIE) · les journaux (240 pas, la couveuse) · le rapport · les empreintes du juge · les mots du mal.' 15 42 920 32 9.5 $GrisFonce)
[void](Nouv-Etiquette 'La pièce reprise-rl/etat.pt (121 Mo) DEMEURE au Drive et au /livrables — hors du pack. L''upload HuggingFace de l''adapter attend SA commande propre.' 15 76 920 20 9.5 $GrisFonce)
[void](Nouv-Etiquette 'La garde UTC : publication_date 2026-12-16 — le bord vit déjà ce jour UTC, le PUBLISH passe d''emblée (la garde demeure après minuit Paris).' 15 96 920 20 9.5 $GrisFonce)
[void](Nouv-Etiquette 'LE LOT — deux pièces, empreintes vérifiées au manifeste au chargement :' 15 122 920 20 10 -Gras $BleuNuit)

$liste = New-Object System.Windows.Forms.ListView
$liste.View = 'Details'
$liste.FullRowSelect = $true
$liste.HeaderStyle = 'Nonclickable'
$liste.Location = New-Object System.Drawing.Point(15, 144)
$liste.Size = New-Object System.Drawing.Size(925, 110)
$liste.Font = New-Object System.Drawing.Font('Consolas', 8.5)
[void]$liste.Columns.Add('lot\fichier', 330)
[void]$liste.Columns.Add('octets', 90)
[void]$liste.Columns.Add('sha256 (32 premiers)', 340)
[void]$liste.Columns.Add('état', 90)
$form.Controls.Add($liste)

[void](Nouv-Etiquette 'LA CIBLE ZENODO :' 15 262 920 20 10 -Gras $BleuNuit)
[void](Nouv-Etiquette 'TRIADE-TRAIN — le concept 10.5281/zenodo.24495491 (LE CONCEPT DU TRAIN, le correctif de l''Entrée 478) : v1.1.0 → v1.2.0 — TRIADE_train_v1.2.0.zip (39 579 854 o) — le parent résolu au bord (le repli : 24701223, le record v1.1.0).' 15 284 920 34 9.5 $GrisFonce)
[void](Nouv-Etiquette 'L''édition, la participation, le kit dev, le corpus : INCHANGÉS — aucune version creuse (la doctrine). Jamais un DOI minté sans la commande explicite.' 15 320 920 20 9.5 $GrisFonce)

$bouton = New-Object System.Windows.Forms.Button
$bouton.Text = 'PUBLIER TRIADE-TRAIN v1.2.0 SUR ZENODO — 1 CLIC'
$bouton.Location = New-Object System.Drawing.Point(15, 348)
$bouton.Size = New-Object System.Drawing.Size(925, 50)
$bouton.BackColor = $Vert
$bouton.ForeColor = [System.Drawing.Color]::White
$bouton.Font = New-Object System.Drawing.Font('Segoe UI', 12, [System.Drawing.FontStyle]::Bold)
$bouton.FlatStyle = 'Standard'
$form.Controls.Add($bouton)

[void](Nouv-Etiquette 'LE JOURNAL DU MOTEUR (suivi en direct — la preuve de chaque geste) :' 15 408 920 20 10 -Gras $BleuNuit)

$rtb = New-Object System.Windows.Forms.RichTextBox
$rtb.Location = New-Object System.Drawing.Point(15, 430)
$rtb.Size = New-Object System.Drawing.Size(925, 288)
$rtb.Font = New-Object System.Drawing.Font('Consolas', 9)
$rtb.ReadOnly = $true
$rtb.BackColor = [System.Drawing.Color]::White
$rtb.DetectUrls = $false
$form.Controls.Add($rtb)

$statut = New-Object System.Windows.Forms.Label
$statut.Text = 'Chargement du lot…'
$statut.Location = New-Object System.Drawing.Point(15, 722)
$statut.Size = New-Object System.Drawing.Size(925, 20)
$statut.Font = New-Object System.Drawing.Font('Segoe UI', 9)
$statut.ForeColor = $BleuNuit
$form.Controls.Add($statut)

$script:LotOk = $false
$script:proc = $null
$script:vu = 0

$timer = New-Object System.Windows.Forms.Timer
$timer.Interval = 400

# --------- le chargement : la verification byte-byte du lot au manifeste -------
$form.Add_Load({
    $script:LotOk = $true
    $man = $null
    $mp = Join-Path $PSScriptRoot 'MANIFESTE-LOT-RL-V120.json'
    if (Test-Path -LiteralPath $mp) {
        $man = Get-Content -LiteralPath $mp -Raw -Encoding UTF8 | ConvertFrom-Json
    }
    $LesLots = @(
        @{ lot = 'lot-rl-v120'; dir = $LotRlDir }
    )
    foreach ($lotDef in $LesLots) {
        $lotM = $null
        if ($man) { $lotM = $man.lots.PSObject.Properties[$lotDef.lot].Value }
        if (-not $lotM) {
            $it = New-Object System.Windows.Forms.ListViewItem(($lotDef.lot + '  — manifeste muet'))
            $it.ForeColor = $Rouge
            [void]$liste.Items.Add($it)
            $script:LotOk = $false
            continue
        }
        foreach ($prop in $lotM.fichiers.PSObject.Properties) {
            $nom = $prop.Name
            $m = $prop.Value
            $p = Join-Path $lotDef.dir $nom
            $taille = '—'; $sha = '—'; $etat = 'MANQUANT'; $couleur = $Rouge
            if (Test-Path -LiteralPath $p) {
                $taille = (Get-Item -LiteralPath $p).Length
                $h = (Get-FileHash -LiteralPath $p -Algorithm SHA256).Hash.ToLower()
                $sha = $h.Substring(0, 32)
                if (($m -ne $null) -and ([int64]$m.octets -eq $taille) -and ($m.sha256 -eq $h)) {
                    $etat = 'OK'; $couleur = $Vert
                } elseif ($m) {
                    $etat = 'ÉCART!'; $couleur = $Rouge; $script:LotOk = $false
                }
            } else { $script:LotOk = $false }
            $it = New-Object System.Windows.Forms.ListViewItem(($lotDef.lot + '\' + $nom))
            [void]$it.SubItems.Add([string]$taille)
            [void]$it.SubItems.Add($sha)
            [void]$it.SubItems.Add($etat)
            $it.ForeColor = $couleur
            [void]$liste.Items.Add($it)
            [System.Windows.Forms.Application]::DoEvents()
        }
    }
    if (-not (Test-Path -LiteralPath $Moteur)) {
        $bouton.Enabled = $false
        $statut.Text = 'moteur_rl.ps1 introuvable — le clic est désactivé.'
        $statut.ForeColor = $Rouge
        return
    }
    $jetonPresent = (Test-Path -LiteralPath $TokenFile) -and
        ((Get-Content -LiteralPath $TokenFile -Raw).Trim().Length -gt 0)
    if (-not $jetonPresent) {
        $script:LotOk = $false
        $bouton.Enabled = $false
        $statut.Text = 'JETON ABSENT (token-zenodo.txt) — le clic est désactivé.'
        $statut.ForeColor = $Rouge
    } elseif ($script:LotOk) {
        $statut.Text = 'Lot vérifié 2/2 byte-byte — prêt. Un clic fait le geste (idempotent : brouillon repris, publié sauté).'
    } else {
        $bouton.Enabled = $false
        $statut.Text = 'ÉCART au lot — le clic est désactivé (retélécharge le lot).'
        $statut.ForeColor = $Rouge
    }
    # l'historique éventuel d'un run précédent, affiché dès l'ouverture
    if (Test-Path -LiteralPath $Journal) {
        $anciennes = [System.IO.File]::ReadAllLines($Journal)
        foreach ($t in $anciennes) { $rtb.AppendText($t + "`r`n") }
        $rtb.SelectionStart = $rtb.Text.Length
        [void]$rtb.ScrollToCaret()
    }
})

# -------------------------------- le clic unique : le moteur est lancé --------
$bouton.Add_Click({
    if (-not $script:LotOk) { return }
    $bouton.Enabled = $false
    $form.Cursor = [System.Windows.Forms.Cursors]::WaitCursor
    $statut.Text = 'EN COURS — newversion, fichiers, métadonnées, PUBLISH, vérification md5… (l envoie du zip de 40 Mo est le plus long à charger)'
    if (Test-Path -LiteralPath $Journal) {
        $script:vu = [System.IO.File]::ReadAllLines($Journal).Count
    } else { $script:vu = 0 }
    $a = "-NoProfile -ExecutionPolicy Bypass -File ""$Moteur"" -LotRlDir ""$LotRlDir"" -TokenFile ""$TokenFile"" -Journal ""$Journal"""
    $script:proc = Start-Process -FilePath 'powershell.exe' -ArgumentList $a -WindowStyle Hidden -PassThru
    $timer.Start()
})

# ------------------------- le journal suivi en direct (toutes les 400 ms) ----
$timer.Add_Tick({
    if (-not $script:proc) { return }
    if (Test-Path -LiteralPath $Journal) {
        try {
            $lignes = [System.IO.File]::ReadAllLines($Journal)
            $n = $lignes.Count
            $fini = $script:proc.HasExited
            $limite = $n - 1
            if (-not $fini) { $limite = $n - 2 }   # la dernière ligne peut être partielle
            while ($script:vu -le $limite) {
                $t = $lignes[$script:vu]
                if ($t -match 'VERT') { $rtb.SelectionColor = $Vert }
                elseif ($t -match 'ROUGE|ÉCART|BLOCAGE|refus') { $rtb.SelectionColor = $Rouge }
                else { $rtb.SelectionColor = [System.Drawing.Color]::Black }
                $rtb.AppendText($t + "`r`n")
                $script:vu++
            }
            $rtb.SelectionStart = $rtb.Text.Length
            [void]$rtb.ScrollToCaret()
        } catch { }
    }
    if (-not $script:proc.HasExited) { return }
    $timer.Stop()
    $form.Cursor = [System.Windows.Forms.Cursors]::Default
    $code = $script:proc.ExitCode
    $vtr = '(pas de verdict)'
    if (Test-Path -LiteralPath $Journal) {
        foreach ($l in [System.IO.File]::ReadAllLines($Journal)) {
            if ($l -like 'RESULTAT|train|*') {
                $champs = $l -split '\|'
                $vtr = ('{0} — {1}' -f $champs[2], $champs[3])
            }
            if ($l -like 'DEJA|train|*') { $vtr = 'DÉJÀ PUBLIÉE (sauté)' }
        }
    }
    $msg = "TRIADE-TRAIN v1.2.0 : $vtr`r`n`r`n" +
        'Le DOI de version résout chez doi.org sous quelques minutes.' + "`r`n" +
        'DIS-LE AU BAC : la chaîne complète suivra (DEPOTS.jsonl, livrables du coffre, OU-TROUVER, miroirs, worklog)' + "`r`n" +
        '— et l upload HuggingFace de l adapter attend SA commande propre.'
    [void][System.Windows.Forms.MessageBox]::Show($form, $msg, 'TRIADE — publication Zenodo (le minting RL-v1)', 'OK', 'Information')
    $statut.Text = "Terminé (code $code). Relance = reprise idempotente."
    $bouton.Text = 'REPRENDRE / RELANCER (idempotent)'
    $bouton.Enabled = $true
})

[void]$form.ShowDialog()
$form.Dispose()
