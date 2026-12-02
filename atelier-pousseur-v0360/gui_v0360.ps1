# gui_v0360.ps1 — TRIADE : le pousseur de l'assemblage Zenodo 1-clic (interface Windows Forms).
# Un clic sur le bouton vert lance moteur_v0360.ps1 (le moteur g reconduit + le
# FLUX UNIQUE : l'édition v0.36.0 au parent v0.35.0 [record 24701234] résolu au bord —
# la participation v1.3.0 mintée au 24701284 demeure CONFORME, HORS du lot) ; le
# journal est suivi en direct ; le jeton est lu de token-zenodo.txt par le moteur
# (jamais affiché).
param(
    [string]$LotEditionDir       = (Join-Path $PSScriptRoot 'lot-edition-v0360'),
    [string]$TokenFile           = (Join-Path $PSScriptRoot 'token-zenodo.txt'),
    [string]$Journal             = (Join-Path $PSScriptRoot 'PUSHER-V0360-JOURNAL.log')
)
Add-Type -AssemblyName System.Windows.Forms
Add-Type -AssemblyName System.Drawing

$Moteur = Join-Path $PSScriptRoot 'moteur_v0360.ps1'
$BleuNuit  = [System.Drawing.Color]::FromArgb(20, 33, 61)
$Vert      = [System.Drawing.Color]::FromArgb(0, 120, 60)
$Rouge     = [System.Drawing.Color]::FromArgb(178, 34, 34)
$GrisFonce = [System.Drawing.Color]::FromArgb(70, 70, 70)

$form = New-Object System.Windows.Forms.Form
$form.Text = 'TRIADE — Pousseur Zenodo (1 clic) — édition v0.36.0 (la vague de l audit)'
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

[void](Nouv-Etiquette 'PUBLIER LE MINTING DE L''ÉDITION v0.36.0 — LE GESTE À UN CLIC (le pousseur de l''assemblage)' 15 12 920 26 14 -Gras $BleuNuit)
[void](Nouv-Etiquette 'Le lot pousse : l''édition v0.36.0 (la vague de l''audit : les sept résidus corrigés aux sources, le linter étendu aux quatre classes C33..C36, la re-mesure close aux quatre familles — qwen14b 36/36 · qwen7b 36/36 · sftdpo 36/36 · tierce 0/36 publiée telle quelle).' 15 42 920 20 9.5 $GrisFonce)
[void](Nouv-Etiquette 'LE PARENT v0.35.0 (le record 24701234) est RÉSOLU AU BORD (jamais un numéro inventé) — la participation v1.3.0 (24701284) demeure CONFORME, HORS du lot ; le train v1.1.0 et le kit dev v1.4.0 au pousseur suite.' 15 61 920 20 9.5 $GrisFonce)
[void](Nouv-Etiquette 'LA GARDE UTC : publication_date 2026-12-02 — le bord vit déjà ce jour (ou plus) : tout passe d''emblée.' 15 80 920 20 9.5 $GrisFonce)
[void](Nouv-Etiquette 'LE LOT — trois pièces au flux unique, empreintes vérifiées au manifeste au chargement :' 15 108 920 20 10 -Gras $BleuNuit)

$liste = New-Object System.Windows.Forms.ListView
$liste.View = 'Details'
$liste.FullRowSelect = $true
$liste.HeaderStyle = 'Nonclickable'
$liste.Location = New-Object System.Drawing.Point(15, 130)
$liste.Size = New-Object System.Drawing.Size(925, 150)
$liste.Font = New-Object System.Drawing.Font('Consolas', 8.5)
[void]$liste.Columns.Add('lot\fichier', 330)
[void]$liste.Columns.Add('octets', 90)
[void]$liste.Columns.Add('sha256 (32 premiers)', 340)
[void]$liste.Columns.Add('état', 90)
$form.Controls.Add($liste)

[void](Nouv-Etiquette 'LES CIBLES ZENODO :' 15 292 920 20 10 -Gras $BleuNuit)
[void](Nouv-Etiquette '1. ÉDITION v0.36.0 — concept 10.5281/zenodo.24367343 : le parent v0.35.0 (24701234) LU AU BORD — soumission · présentation · complet (la vague de l''audit, l''écart intégral depuis v0.35.0)' 15 314 920 20 9.5 $GrisFonce)
[void](Nouv-Etiquette 'La participation v1.3.0 (24701284) : MINTÉE LE 01/12 ET CONFORME byte-byte — aucune v1.3.1 requise (l''Entrée 486) ; corpus v2.1 : INCHANGÉ — aucune version creuse (la doctrine).' 15 334 920 20 9.5 $GrisFonce)
[void](Nouv-Etiquette 'Le train v1.1.0 et le kit dev v1.4.0 : AU POUSSEUR SUITE (l''autre lot, à ses gestes propres).' 15 354 920 20 9.5 $GrisFonce)

$bouton = New-Object System.Windows.Forms.Button
$bouton.Text = 'PUBLIER L''ÉDITION v0.36.0 — 1 CLIC'
$bouton.Location = New-Object System.Drawing.Point(15, 382)
$bouton.Size = New-Object System.Drawing.Size(925, 50)
$bouton.BackColor = $Vert
$bouton.ForeColor = [System.Drawing.Color]::White
$bouton.Font = New-Object System.Drawing.Font('Segoe UI', 12, [System.Drawing.FontStyle]::Bold)
$bouton.FlatStyle = 'Standard'
$form.Controls.Add($bouton)

[void](Nouv-Etiquette 'LE JOURNAL DU MOTEUR (suivi en direct — la preuve de chaque geste) :' 15 442 920 20 10 -Gras $BleuNuit)

$rtb = New-Object System.Windows.Forms.RichTextBox
$rtb.Location = New-Object System.Drawing.Point(15, 464)
$rtb.Size = New-Object System.Drawing.Size(925, 254)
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
    $mp = Join-Path $PSScriptRoot 'MANIFESTE-LOT-V0360.json'
    if (Test-Path -LiteralPath $mp) {
        $man = Get-Content -LiteralPath $mp -Raw -Encoding UTF8 | ConvertFrom-Json
    }
    $LesLots = @(
        @{ lot = 'lot-edition-v0360'; dir = $LotEditionDir }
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
                if (($m -ne $null) -and ([int64]$m.bytes -eq $taille) -and ($m.sha256 -eq $h)) {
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
        $statut.Text = 'moteur_v0360.ps1 introuvable — le clic est désactivé.'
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
        $statut.Text = 'Lot vérifié 3/3 byte-byte — prêt. Un clic fait le geste (idempotent : le parent lu au bord, le brouillon repris, le publié sauté).'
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
    $statut.Text = 'EN COURS — le parent lu au bord, newversion, fichiers, métadonnées, PUBLISH, vérification md5…'
    if (Test-Path -LiteralPath $Journal) {
        $script:vu = [System.IO.File]::ReadAllLines($Journal).Count
    } else { $script:vu = 0 }
    $a = "-NoProfile -ExecutionPolicy Bypass -File ""$Moteur"" -LotEditionDir ""$LotEditionDir"" -TokenFile ""$TokenFile"" -Journal ""$Journal"""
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
    $ved = '(pas de verdict)'
    if (Test-Path -LiteralPath $Journal) {
        foreach ($l in [System.IO.File]::ReadAllLines($Journal)) {
            if ($l -like 'RESULTAT|edition|*') {
                $champs = $l -split '\|'
                $ved = ('{0} — {1}' -f $champs[2], $champs[3])
            }
            if ($l -like 'DEJA|edition|*') { $ved = 'DÉJÀ PUBLIÉE (sautée)' }
        }
    }
    $msg = "ÉDITION v0.36.0 : $ved`r`n`r`n" +
        'Les DOI de version résolvent chez doi.org sous quelques minutes.' + "`r`n" +
        'DIS-LE AU BAC : la chaîne complète suivra (DEPOTS.jsonl, les livrables du coffre, l OU-TROUVER,' + "`r`n" +
        'les supersédés, les miroirs, le worklog) — la chaîne de l Entrée 486 reconduite pour le record.'
    [void][System.Windows.Forms.MessageBox]::Show($form, $msg, 'TRIADE — publication Zenodo (le pousseur mis à jour)', 'OK', 'Information')
    $statut.Text = "Terminé (code $code). Relance = reprise idempotente."
    $bouton.Text = 'REPRENDRE / RELANCER (idempotent)'
    $bouton.Enabled = $true
})

[void]$form.ShowDialog()
$form.Dispose()
