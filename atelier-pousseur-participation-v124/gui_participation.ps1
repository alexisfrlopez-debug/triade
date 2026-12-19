# gui_participation.ps1 — TRIADE : le pousseur PARTICIPATION Zenodo 1-clic (interface Windows Forms, v1.2.4).
# PARTICIPATION v1.2.4 (le 19/12/2026, S02-Bêta) : portage du v1.2.3 éprouvé (le minting
# du kit dev v1.4.5, le clic vécu du maître du 18/12) — SEULS la cible (le concept
# PARTICIPATION 24497299), le lot, la date et les textes changent. LES DEUX CORRECTIFS
# DU PORTAGE, nommés :
#   1. LA LIGNE DU CLIC : le v1.2.3 lançait le moteur sous le nom -LotEditionDir (le
#      résidu du portage v122 — le moteur v1.2.2 s'appelait moteur_edition.ps1 et
#      avait ce paramètre ; le moteur du v1.2.3 ne le connaît pas) : le v1.2.4 porte
#      -LotParticipationDir, le paramètre même du moteur v1.2.4 ;
#   2. LE COMPTE DU LOT : le v1.2.3 disait « 4/4 » (le résidu du v122 : le lot
#      ÉDITION portait quatre pièces) — le manifeste porte DEUX pièces (le pack +
#      les métadonnées) : « 2/2 ».
# Le v1.2.1 d'antan portait :
#   1. la ligne d'état vivait SOUS le bord visible de la fenêtre (la taille donnée
#      était la taille EXTÉRIEURE — le bas de la fenêtre coupait la raison) :
#      ClientSize désormais, la raison VIT EN GRAND juste au-dessus du bouton ;
#   2. LE JETON NE COUPE PLUS LE CLIC : s'il manque, une boîte masquée te le
#      demande AU CLIC, le pose en token-zenodo.txt (UTF-8 sans BOM) à côté du
#      moteur, puis le geste part — fin du piège « token-zenodo.txt absent,
#      mal nommé ou vide » ;
#   3. les écarts du lot NOMMÉS pièce par pièce (manquant / écart d'empreinte /
#      hors manifeste / illisible) dans la raison en grand ;
#   4. un bouton RE-VÉRIFIE : pose le jeton ou réextrait le pack pendant que la
#      fenêtre vit, puis RE-VÉRIFIE sans relancer.
# Le moteur reconduit : la voie des quatre formes de creators, l'idempotence
# entière, le nettoyage, le parent résolu au bord ; le journal est suivi en
# direct ; le jeton est lu de token-zenodo.txt par le moteur (jamais affiché).

param(
    [string]$LotParticipationDir = (Join-Path $PSScriptRoot 'lot-participation-v124'),
    [string]$TokenFile = (Join-Path $PSScriptRoot 'token-zenodo.txt'),
    [string]$Journal   = (Join-Path $PSScriptRoot 'PUSHER-PARTICIPATION-V124-JOURNAL.log'),
    [string]$Manifeste = (Join-Path $PSScriptRoot 'MANIFESTE-LOT-PARTICIPATION-V124.json')
)
Add-Type -AssemblyName System.Windows.Forms
Add-Type -AssemblyName System.Drawing

$Moteur = Join-Path $PSScriptRoot 'moteur_participation.ps1'
$BleuNuit  = [System.Drawing.Color]::FromArgb(20, 33, 61)
$Vert      = [System.Drawing.Color]::FromArgb(0, 120, 60)
$Rouge     = [System.Drawing.Color]::FromArgb(178, 34, 34)
$GrisFonce = [System.Drawing.Color]::FromArgb(70, 70, 70)
$OrangeFonce = [System.Drawing.Color]::FromArgb(180, 96, 0)

$form = New-Object System.Windows.Forms.Form
$form.Text = 'TRIADE — Pousseur PARTICIPATION Zenodo (1 clic) — le pack de participation v1.5.0 — pousseur v1.2.4'
$form.ClientSize = New-Object System.Drawing.Size(950, 766)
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

[void](Nouv-Etiquette 'PUBLIER LE PACK DE PARTICIPATION v1.5.0 — LA MISE À JOUR DE L''INDEX-DOI AUX DOI COURANTS, LE GESTE À UN CLIC' 15 10 920 24 13.5 -Gras $BleuNuit)
[void](Nouv-Etiquette 'Le lot pousse LE PACK v1.5.0 ENTIER : les CINQ KITS COURANTS (édition v0.42.0 · kit dev v1.4.5 · train v1.2.0 · présentation · soumission) + la réplication v1.0.1 reconduite byte-byte + le complément v0420 + L''INDEX-DOI porté aux DOI du jour — LE PACK UNIQUE au manifeste.' 15 36 920 30 9.5 $GrisFonce)
[void](Nouv-Etiquette 'La pré-vérification est VERTE au bac : les DIX COMMANDES vécues à l''arbre du participant rejoué (porte V1..V7+L1..L43 · 42/42 mutations · valeurs zéro perdue zéro fabriquée · provenance CONFORME · sceau 14 arbres · LA GARDE VERTE · 5/5 négatifs · le κ VERT) · l''autotest du scellage rejugé depuis le zip même.' 15 67 920 18 9.5 $GrisFonce)
[void](Nouv-Etiquette 'La garde UTC : publication_date 2026-12-19 — la date de naissance du pack v1.5.0 : le bord la vit déjà ou la vivra hier au pire, le PUBLISH passe d''emblée (la garde demeure après minuit Paris).' 15 86 920 18 9.5 $GrisFonce)
[void](Nouv-Etiquette 'Reconduit du v1.2.3 : si le jeton manque, LE CLIC DEMEURE — une boîte masquée te demandera ton jeton Zenodo au clic et le posera en token-zenodo.txt à côté du moteur. Et toute raison de blocage s''affiche EN GRAND, juste au-dessus du bouton.' 15 105 920 30 9.5 $OrangeFonce)

[void](Nouv-Etiquette 'LE LOT — deux pièces (le pack + les métadonnées), empreintes vérifiées au manifeste au chargement :' 15 136 920 18 10 -Gras $BleuNuit)

$liste = New-Object System.Windows.Forms.ListView
$liste.View = 'Details'
$liste.FullRowSelect = $true
$liste.HeaderStyle = 'Nonclickable'
$liste.Location = New-Object System.Drawing.Point(15, 154)
$liste.Size = New-Object System.Drawing.Size(920, 148)
$liste.Font = New-Object System.Drawing.Font('Consolas', 8.5)
[void]$liste.Columns.Add('lot\fichier', 330)
[void]$liste.Columns.Add('octets', 90)
[void]$liste.Columns.Add('sha256 (32 premiers)', 330)
[void]$liste.Columns.Add('état', 110)
$form.Controls.Add($liste)

[void](Nouv-Etiquette 'LA CIBLE ZENODO :' 15 308 920 18 10 -Gras $BleuNuit)
[void](Nouv-Etiquette 'LA PARTICIPATION — le concept 10.5281/zenodo.24497299 : v1.4.0 → v1.5.0 — LE PACK UNIQUE v1.5.0 (l''INDEX-DOI porté aux DOI courants : édition v0.42.0 · kit v1.4.5 · train v1.2.0) — le parent résolu au bord (le repli : 24871564, le record v1.4.0).' 15 326 920 32 9.5 $GrisFonce)
[void](Nouv-Etiquette 'L''édition (la spécification v0.15.24 À SA COMMANDE), le kit dev v1.4.5 (minté hier), le train, le corpus : INCHANGÉS — aucune version creuse (la doctrine). Jamais un DOI minté sans la commande explicite. Le resource_type honnête : publication-other (le json du lot le porte).' 15 359 920 18 9.5 $GrisFonce)

# ------------------- LA RAISON EN GRAND : pourquoi le clic vit ou meurt -------
$raison = Nouv-Etiquette 'VÉRIFICATION DU LOT EN COURS…' 15 380 920 36 10 -Gras $OrangeFonce

$bouton = New-Object System.Windows.Forms.Button
$bouton.Text = 'PUBLIER LE PACK DE PARTICIPATION v1.5.0 SUR ZENODO — 1 CLIC'
$bouton.Location = New-Object System.Drawing.Point(15, 418)
$bouton.Size = New-Object System.Drawing.Size(920, 46)
$bouton.BackColor = $Vert
$bouton.ForeColor = [System.Drawing.Color]::White
$bouton.Font = New-Object System.Drawing.Font('Segoe UI', 12, [System.Drawing.FontStyle]::Bold)
$bouton.FlatStyle = 'Standard'
$bouton.Enabled = $false
$form.Controls.Add($bouton)

$reverif = New-Object System.Windows.Forms.Button
$reverif.Text = 'RE-VÉRIFIER LE LOT MAINTENANT (jeton posé à la main ou pack réextrait)'
$reverif.Location = New-Object System.Drawing.Point(15, 468)
$reverif.Size = New-Object System.Drawing.Size(460, 24)
$reverif.BackColor = [System.Drawing.Color]::FromArgb(225, 225, 218)
$reverif.ForeColor = $GrisFonce
$reverif.Font = New-Object System.Drawing.Font('Segoe UI', 8.5)
$reverif.FlatStyle = 'Standard'
$form.Controls.Add($reverif)

[void](Nouv-Etiquette 'LE JOURNAL DU MOTEUR (suivi en direct — la preuve de chaque geste) :' 15 498 920 18 10 -Gras $BleuNuit)

$rtb = New-Object System.Windows.Forms.RichTextBox
$rtb.Location = New-Object System.Drawing.Point(15, 516)
$rtb.Size = New-Object System.Drawing.Size(920, 212)
$rtb.Font = New-Object System.Drawing.Font('Consolas', 9)
$rtb.ReadOnly = $true
$rtb.BackColor = [System.Drawing.Color]::White
$rtb.DetectUrls = $false
$form.Controls.Add($rtb)

$statut = New-Object System.Windows.Forms.Label
$statut.Text = 'Chargement du lot…'
$statut.Location = New-Object System.Drawing.Point(15, 732)
$statut.Size = New-Object System.Drawing.Size(920, 20)
$statut.Font = New-Object System.Drawing.Font('Segoe UI', 9)
$statut.ForeColor = $BleuNuit
$form.Controls.Add($statut)

$script:LotOk = $false
$script:MoteurPresent = $false
$script:JetonOk = $false
$script:EcartsNoms = @()
$script:proc = $null
$script:vu = 0

$timer = New-Object System.Windows.Forms.Timer
$timer.Interval = 400

# --------- l'état affiché : la raison en grand + la ligne d'état + le clic ----
function MAJ-Etat {
    $statut.ForeColor = $BleuNuit
    if (-not $script:MoteurPresent) {
        $raison.Text = 'LE CLIC EST COUPÉ — moteur_participation.ps1 introuvable à côté de gui_participation.ps1 : le pack est incomplet. Retélécharge le zip du /livrables du coffre, détruis le dossier, réextrait ENTIER, puis RE-VÉRIFIE.'
        $raison.ForeColor = $Rouge
        $bouton.Enabled = $false
        $statut.Text = 'moteur_participation.ps1 introuvable — le clic est désactivé.'
        $statut.ForeColor = $Rouge
        return
    }
    if (-not $script:LotOk) {
        $noms = ($script:EcartsNoms -join ' ; ')
        $raison.Text = "LE CLIC EST COUPÉ — ÉCART AU LOT ($($script:EcartsNoms.Count)) : $noms — le pack est corrompu ou incomplet. Retélécharge le zip du /livrables du coffre, détruis le dossier, réextrait, puis RE-VÉRIFIE."
        $raison.ForeColor = $Rouge
        $bouton.Enabled = $false
        $statut.Text = 'ÉCART au lot — le clic est désactivé (retélécharge le pack, réextrait, RE-VÉRIFIE).'
        $statut.ForeColor = $Rouge
        return
    }
    if (-not $script:JetonOk) {
        $raison.Text = 'LOT VÉRIFIÉ 2/2 BYTE-BYTE — JETON ABSENT (token-zenodo.txt) : LE CLIC DEMEURE QUAND MÊME. La fenêtre te demandera ton jeton Zenodo dans une boîte masquée, le posera à côté du moteur, puis le geste partira.'
        $raison.ForeColor = $OrangeFonce
        $bouton.Enabled = $true
        $statut.Text = 'Lot vérifié 2/2 byte-byte. Le jeton manque — le clic te le demandera (ou pose token-zenodo.txt à côté du moteur, puis RE-VÉRIFIE).'
        return
    }
    $raison.Text = 'PRÊT — lot vérifié 2/2 byte-byte, jeton posé : UN CLIC fait le geste (idempotent : brouillon repris, publié sauté).'
    $raison.ForeColor = $Vert
    $bouton.Enabled = $true
    $statut.Text = 'Prêt — un clic fait le geste (idempotent : brouillon repris, publié sauté).'
}

# ------------------- la vérification byte-byte du lot au manifeste ------------
function Verifie-Lot {
    $script:LotOk = $true
    $script:EcartsNoms = @()
    $liste.Items.Clear()
    $man = $null
    if (Test-Path -LiteralPath $Manifeste) {
        try { $man = Get-Content -LiteralPath $Manifeste -Raw -Encoding UTF8 | ConvertFrom-Json } catch { $man = $null }
    }
    if (-not $man) {
        $it = New-Object System.Windows.Forms.ListViewItem('MANIFESTE-LOT-PARTICIPATION-V124.json — MANQUANT OU ILLISIBLE (pack incomplet)')
        $it.ForeColor = $Rouge
        [void]$liste.Items.Add($it)
        $script:LotOk = $false
        $script:EcartsNoms += 'MANIFESTE-LOT-PARTICIPATION-V124.json (manquant)'
    } else {
        $LesLots = @(
            @{ lot = 'lot-participation-v124'; dir = $LotParticipationDir }
        )
        foreach ($lotDef in $LesLots) {
            $lotM = $null
            if ($man) { $lotM = $man.lots.PSObject.Properties[$lotDef.lot].Value }
            if (-not $lotM) {
                $it = New-Object System.Windows.Forms.ListViewItem(($lotDef.lot + '  — manifeste muet'))
                $it.ForeColor = $Rouge
                [void]$liste.Items.Add($it)
                $script:LotOk = $false
                $script:EcartsNoms += ($lotDef.lot + ' (manifeste muet)')
                continue
            }
            foreach ($prop in $lotM.fichiers.PSObject.Properties) {
                $nom = $prop.Name
                $m = $prop.Value
                $p = Join-Path $lotDef.dir $nom
                $taille = '—'; $sha = '—'; $etat = 'MANQUANT'; $couleur = $Rouge
                if (Test-Path -LiteralPath $p) {
                    try {
                        $taille = (Get-Item -LiteralPath $p).Length
                        $h = (Get-FileHash -LiteralPath $p -Algorithm SHA256).Hash.ToLower()
                        $sha = $h.Substring(0, 32)
                        if (($m -ne $null) -and ([int64]$m.octets -eq $taille) -and ($m.sha256 -eq $h)) {
                            $etat = 'OK'; $couleur = $Vert
                        } elseif ($m) {
                            $etat = 'ÉCART!'; $couleur = $Rouge; $script:LotOk = $false
                            $script:EcartsNoms += ($lotDef.lot + '\' + $nom + ' (empreinte)')
                        } else {
                            $etat = 'HORS-MANIFESTE'; $couleur = $Rouge; $script:LotOk = $false
                            $script:EcartsNoms += ($lotDef.lot + '\' + $nom + ' (hors manifeste)')
                        }
                    } catch {
                        $etat = 'ILLISIBLE'; $couleur = $Rouge; $script:LotOk = $false
                        $script:EcartsNoms += ($lotDef.lot + '\' + $nom + ' (illisible)')
                    }
                } else {
                    $script:LotOk = $false
                    $script:EcartsNoms += ($lotDef.lot + '\' + $nom + ' (manquant)')
                }
                $it = New-Object System.Windows.Forms.ListViewItem(($lotDef.lot + '\' + $nom))
                [void]$it.SubItems.Add([string]$taille)
                [void]$it.SubItems.Add($sha)
                [void]$it.SubItems.Add($etat)
                $it.ForeColor = $couleur
                [void]$liste.Items.Add($it)
                [System.Windows.Forms.Application]::DoEvents()
            }
        }
    }
    $script:MoteurPresent = (Test-Path -LiteralPath $Moteur)
    $script:JetonOk = $false
    if (Test-Path -LiteralPath $TokenFile) {
        try {
            $c = (Get-Content -LiteralPath $TokenFile -Raw).Trim()
            if ($c) { $script:JetonOk = $true }
        } catch { }
    }
    MAJ-Etat
}

# ----------------- la boîte masquée : le jeton posé AU CLIC, pas avant --------
function Demande-Jeton {
    $fJ = New-Object System.Windows.Forms.Form
    $fJ.Text = 'TRIADE — POSE TON JETON ZENODO (une seule fois)'
    $fJ.ClientSize = New-Object System.Drawing.Size(496, 180)
    $fJ.StartPosition = 'CenterParent'
    $fJ.FormBorderStyle = 'FixedSingle'
    $fJ.MaximizeBox = $false
    $fJ.BackColor = [System.Drawing.Color]::FromArgb(250, 250, 246)

    $e1 = New-Object System.Windows.Forms.Label
    $e1.Text = 'COLLE TON JETON ZENODO (le même que les pousseurs d''antan) :'
    $e1.Location = New-Object System.Drawing.Point(12, 12)
    $e1.Size = New-Object System.Drawing.Size(470, 18)
    $e1.Font = New-Object System.Drawing.Font('Segoe UI', 9.5, [System.Drawing.FontStyle]::Bold)
    $e1.ForeColor = $BleuNuit
    $fJ.Controls.Add($e1)

    $e2 = New-Object System.Windows.Forms.Label
    $e2.Text = 'Il sera posé dans token-zenodo.txt À CÔTÉ DU MOTEUR — jamais affiché, jamais copié ailleurs.'
    $e2.Location = New-Object System.Drawing.Point(12, 32)
    $e2.Size = New-Object System.Drawing.Size(470, 18)
    $e2.Font = New-Object System.Drawing.Font('Segoe UI', 8.5)
    $e2.ForeColor = $GrisFonce
    $fJ.Controls.Add($e2)

    $txt = New-Object System.Windows.Forms.TextBox
    $txt.Location = New-Object System.Drawing.Point(12, 56)
    $txt.Size = New-Object System.Drawing.Size(470, 22)
    $txt.Font = New-Object System.Drawing.Font('Consolas', 9.5)
    $txt.UseSystemPasswordChar = $true
    $fJ.Controls.Add($txt)

    $voir = New-Object System.Windows.Forms.CheckBox
    $voir.Text = 'afficher en clair'
    $voir.Location = New-Object System.Drawing.Point(12, 84)
    $voir.Size = New-Object System.Drawing.Size(130, 18)
    $voir.Font = New-Object System.Drawing.Font('Segoe UI', 8.5)
    $fJ.Controls.Add($voir)
    $voir.Add_CheckedChanged({ $txt.UseSystemPasswordChar = (-not $voir.Checked) })

    $e3 = New-Object System.Windows.Forms.Label
    $e3.Text = ''
    $e3.Location = New-Object System.Drawing.Point(12, 138)
    $e3.Size = New-Object System.Drawing.Size(470, 34)
    $e3.Font = New-Object System.Drawing.Font('Segoe UI', 8.5)
    $e3.ForeColor = $Rouge
    $fJ.Controls.Add($e3)

    $bOk = New-Object System.Windows.Forms.Button
    $bOk.Text = 'POSER LE JETON'
    $bOk.Location = New-Object System.Drawing.Point(274, 106)
    $bOk.Size = New-Object System.Drawing.Size(106, 26)
    $bOk.BackColor = $Vert
    $bOk.ForeColor = [System.Drawing.Color]::White
    $fJ.Controls.Add($bOk)

    $bAnn = New-Object System.Windows.Forms.Button
    $bAnn.Text = 'ANNULER'
    $bAnn.Location = New-Object System.Drawing.Point(386, 106)
    $bAnn.Size = New-Object System.Drawing.Size(96, 26)
    $bAnn.BackColor = [System.Drawing.Color]::FromArgb(225, 225, 218)
    $bAnn.ForeColor = $GrisFonce
    $fJ.Controls.Add($bAnn)

    $script:JetonChoixOk = $false
    $bOk.Add_Click({
        $c = ('' + $txt.Text)
        $lignes = $c -split "`r?`n"
        $c = ''
        foreach ($l in $lignes) { $c = $l.Trim(); if ($c) { break } }
        if (-not $c) { $e3.Text = 'LE COLLAGE EST VIDE — colle le jeton, ou Annule.'; return }
        if ($c.Length -lt 10) { $e3.Text = 'JETON TROP COURT (' + $c.Length + ' caractères) — probable collage manqué : recolle, ou Annule.'; return }
        $script:JetonChoixOk = $true
        $fJ.Close()
    })
    $bAnn.Add_Click({ $script:JetonChoixOk = $false; $fJ.Close() })
    $fJ.AcceptButton = $bOk
    $fJ.CancelButton = $bAnn
    [void]$fJ.ShowDialog($form)
    if (-not $script:JetonChoixOk) { return $null }
    $c = ('' + $txt.Text)
    $lignes = $c -split "`r?`n"
    foreach ($l in $lignes) { $c = $l.Trim(); if ($c) { break } }
    return $c
}

# -------------------------------- le clic unique : le moteur est lancé --------
$bouton.Add_Click({
    if (-not $script:LotOk) { return }
    if (-not $script:JetonOk) {
        $statut.ForeColor = $OrangeFonce
        $statut.Text = 'Le jeton manque — la boîte s''ouvre : colle ton jeton Zenodo.'
        [System.Windows.Forms.Application]::DoEvents()
        $jeton = Demande-Jeton
        if (-not $jeton) {
            $statut.ForeColor = $Rouge
            $statut.Text = 'JETON NON POSÉ — le geste attend. (Ou pose token-zenodo.txt à côté du moteur, puis RE-VÉRIFIE.)'
            return
        }
        try {
            [System.IO.File]::WriteAllText($TokenFile, $jeton, (New-Object System.Text.UTF8Encoding($false)))
        } catch {
            $statut.ForeColor = $Rouge
            $statut.Text = "ÉCRITURE IMPOSSIBLE de token-zenodo.txt : $($_.Exception.Message)"
            return
        }
        $script:JetonOk = $true
        MAJ-Etat
        $statut.ForeColor = $BleuNuit
        $statut.Text = 'Jeton posé par la fenêtre (token-zenodo.txt, UTF-8 sans BOM) — le geste part.'
    }
    $bouton.Enabled = $false
    $form.Cursor = [System.Windows.Forms.Cursors]::WaitCursor
    $statut.ForeColor = $BleuNuit
    $statut.Text = 'EN COURS — newversion, le pack, métadonnées, PUBLISH, vérification md5… (l''envoi du PACK de 202 Mo est le plus long — quelques minutes selon ta liaison)'
    if (Test-Path -LiteralPath $Journal) {
        $script:vu = [System.IO.File]::ReadAllLines($Journal).Count
    } else { $script:vu = 0 }
    $a = "-NoProfile -ExecutionPolicy Bypass -File ""$Moteur"" -LotParticipationDir ""$LotParticipationDir"" -TokenFile ""$TokenFile"" -Journal ""$Journal"""
    $script:proc = Start-Process -FilePath 'powershell.exe' -ArgumentList $a -WindowStyle Hidden -PassThru -WorkingDirectory $PSScriptRoot
    $timer.Start()
})

# --------------------------- le RE-VÉRIFIE : sans relancer la fenêtre ----------
$reverif.Add_Click({
    $court = $false
    try { if ($script:proc -and (-not $script:proc.HasExited)) { $court = $true } } catch { }
    if ($court) {
        $statut.Text = 'Le moteur court — pas de re-vérification pendant le geste.'
        return
    }
    $statut.ForeColor = $BleuNuit
    $statut.Text = 'Re-vérification du lot…'
    [System.Windows.Forms.Application]::DoEvents()
    Verifie-Lot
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
            if ($l -like 'RESULTAT|participation|*') {
                $champs = $l -split '\|'
                if ($champs.Count -ge 5) { $vtr = ('{0} — DOI {1} (record {2})' -f $champs[2], $champs[3], $champs[4]) }
                else { $vtr = ('{0} — {1}' -f $champs[2], $champs[3]) }
            }
            if ($l -like 'DEJA|participation|*') { $vtr = 'DÉJÀ PUBLIÉ (sauté)' }
        }
    }
    $msg = "LA PARTICIPATION v1.5.0 : $vtr`r`n`r`n" +
        'Le DOI de version résout chez doi.org sous quelques minutes.' + "`r`n" +
        'DIS-LE AU BAC : la chaîne complète suivra (DEPOTS.jsonl à l entrée participation v1.5.0, le zip au /livrables du coffre,' + "`r`n" +
        'OU-TROUVER, miroirs, worklog).'
    if ($code -eq 2) {
        $msg = "LA PARTICIPATION v1.5.0 : le moteur s'est arrêté AVANT le bord (code 2 : lot ou jeton refusé)." + "`r`n`r`n" +
            'Relis les lignes ROUGES du journal ci-dessus — puis RE-VÉRIFIE (lot) ou repose le jeton (boîte au clic).'
    }
    [void][System.Windows.Forms.MessageBox]::Show($form, $msg, 'TRIADE — publication Zenodo (le minting du pack de participation v1.5.0)', 'OK', 'Information')
    $statut.ForeColor = $BleuNuit
    $statut.Text = "Terminé (code $code). Relance = reprise idempotente."
    $bouton.Text = 'REPRENDRE / RELANCER (idempotent)'
    $bouton.Enabled = $true
})

# ------- à l'ouverture : la fenêtre se montre, PUIS le lot se vérifie --------
$form.Add_Shown({
    Verifie-Lot
    if (Test-Path -LiteralPath $Journal) {
        try {
            $anciennes = [System.IO.File]::ReadAllLines($Journal)
            foreach ($t in $anciennes) { $rtb.AppendText($t + "`r`n") }
            $rtb.SelectionStart = $rtb.Text.Length
            [void]$rtb.ScrollToCaret()
        } catch { }
    }
})

[void]$form.ShowDialog()
$form.Dispose()
