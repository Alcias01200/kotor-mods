# Appliquer la traduction francaise aux mods KOTOR II (TSL)
# Alcias01200 & Claude (Anthropic) - v1.0.1 (correctif : dossiers contenant des crochets [ ])
# Remplace, dans les mods d'origine decompresses, les fichiers anglais
# par leurs versions francaises. A lancer AVANT d'installer les mods.

$ErrorActionPreference = 'Stop'
$ici     = Split-Path -Parent $MyInvocation.MyCommand.Path
$source  = Join-Path (Split-Path -Parent $ici) 'mods'

Write-Host ''
Write-Host '=== Patch de traduction française - mods KOTOR II ===' -ForegroundColor Cyan
Write-Host ''
if (-not (Test-Path -LiteralPath $source)) { Write-Host "Dossier introuvable : $source" -ForegroundColor Red; Read-Host 'Entrée pour quitter'; exit 1 }

# --- Choix du dossier contenant les mods decompresses ---
$racine = $null
try {
    Add-Type -AssemblyName System.Windows.Forms
    $dlg = New-Object System.Windows.Forms.FolderBrowserDialog
    $dlg.Description = 'Choisissez le dossier où vous avez décompressé les mods d''origine (en anglais)'
    if ($dlg.ShowDialog() -eq 'OK') { $racine = $dlg.SelectedPath }
} catch {}
if (-not $racine) { $racine = Read-Host 'Chemin du dossier contenant les mods décompressés' }
$racine = $racine.Trim('"')
if (-not (Test-Path -LiteralPath $racine -PathType Container)) { Write-Host "Dossier introuvable : $racine" -ForegroundColor Red; Read-Host 'Entrée pour quitter'; exit 1 }

Write-Host "Dossier des mods : $racine"
Write-Host 'Analyse des dossiers...'
$tousDossiers = @(Get-Item -LiteralPath $racine) + @(Get-ChildItem -LiteralPath $racine -Directory -Recurse -ErrorAction SilentlyContinue |
    Where-Object { $_.FullName -notlike '*\_originaux_anglais*' })

$sauvegarde = Join-Path $racine '_originaux_anglais'
$rapport    = New-Object System.Collections.Generic.List[string]
$ok = 0; $absents = 0; $douteux = 0

$utilises = New-Object 'System.Collections.Generic.HashSet[string]'
function Norm($t) { return ($t.ToLower() -replace '[^a-z0-9]', '') }
function Score($cible, $fichiers) {
    $n = 0
    foreach ($f in $fichiers) { if (Test-Path -LiteralPath (Join-Path $cible $f)) { $n++ } }
    return $n
}

foreach ($mod in Get-ChildItem -LiteralPath $source -Directory | Sort-Object Name) {
    $num = 0
    foreach ($paquet in Get-ChildItem -LiteralPath $mod.FullName -Directory) {
        $num++
        $fichiers = @(Get-ChildItem -LiteralPath $paquet.FullName -File -Recurse | ForEach-Object { $_.FullName.Substring($paquet.FullName.Length + 1) })
        if ($fichiers.Count -eq 0) { continue }

        # 1) dossiers portant le meme nom que dans le mod d'origine
        $candidats = @($tousDossiers | Where-Object { $_.Name -ieq $paquet.Name })
        # (et leur dossier parent : archives qui contiennent un sous-dossier du meme nom)
        $candidats += @($candidats | ForEach-Object { $_.Parent })
        # 2) dossiers renommes (ex. telechargement Nexus : nom-1234-1-0)
        $cle = Norm $paquet.Name
        $cle = $cle.Substring(0, [math]::Min(10, $cle.Length))
        $candidats += @($tousDossiers | Where-Object { (Norm $_.Name).StartsWith($cle) })
        $candidats = @($candidats | Where-Object { -not $utilises.Contains($_.FullName) })

        $meilleur = $null; $max = 0
        foreach ($c in $candidats) { $s = Score $c.FullName $fichiers; if ($s -gt $max) { $max = $s; $meilleur = $c } }

        if (-not $meilleur -and $candidats.Count -gt 0) {
            $douteux++
            $rapport.Add("VERSION DIFFERENTE ? (non traduit) : $($mod.Name)  [$($candidats[0].FullName)]  aucun fichier reconnu")
            Write-Host "  version différente ? : $($paquet.Name) - ignoré" -ForegroundColor Yellow
            continue
        }
        if (-not $meilleur) {
            $absents++
            $rapport.Add("INTROUVABLE : $($mod.Name)  [$($paquet.Name)]")
            Write-Host "  introuvable : $($paquet.Name)" -ForegroundColor DarkYellow
            continue
        }
        # Controle de version : la plupart des fichiers traduits doivent exister dans le mod
        if ($max -lt [math]::Ceiling($fichiers.Count * 0.5)) {
            $douteux++
            $rapport.Add("VERSION DIFFERENTE ? (non traduit) : $($mod.Name)  [$($meilleur.FullName)]  $max/$($fichiers.Count) fichiers reconnus")
            Write-Host "  version différente ? : $($paquet.Name) - ignoré" -ForegroundColor Yellow
            continue
        }

        if ($meilleur.FullName -ne (Get-Item -LiteralPath $racine).FullName) { [void]$utilises.Add($meilleur.FullName) }
        try {
        foreach ($f in $fichiers) {
            $dest = Join-Path $meilleur.FullName $f
            if (Test-Path -LiteralPath $dest) {
                $bak = Join-Path (Join-Path $sauvegarde "$($mod.Name)-$num") $f
                New-Item -ItemType Directory -Force -Path (Split-Path $bak) | Out-Null
                if (-not (Test-Path -LiteralPath $bak)) { Copy-Item -LiteralPath $dest $bak -Force }
            } else {
                New-Item -ItemType Directory -Force -Path (Split-Path $dest) | Out-Null
            }
            Copy-Item -LiteralPath (Join-Path $paquet.FullName $f) $dest -Force
        }
        } catch {
            $douteux++
            $rapport.Add("ERREUR (copie incomplète) : $($mod.Name)  [$($meilleur.FullName)]  $($_.Exception.Message)")
            Write-Host "  ERREUR : $($paquet.Name) - $($_.Exception.Message)" -ForegroundColor Red
            continue
        }
        $ok++
        $rapport.Add("TRADUIT : $($mod.Name)  ->  $($meilleur.FullName)  ($($fichiers.Count) fichiers)")
        Write-Host "  traduit : $($paquet.Name)" -ForegroundColor Green
    }
}

$fichierRapport = Join-Path $racine 'rapport_traduction.txt'
$entete = @("Patch de traduction FR - rapport du $(Get-Date)", "Dossier : $racine",
            "Traduits : $ok   Introuvables : $absents   Version différente : $douteux",
            "Originaux anglais sauvegardés dans : $sauvegarde", '')
($entete + $rapport) | Set-Content -Path $fichierRapport -Encoding UTF8

Write-Host ''
Write-Host "Mods traduits : $ok   introuvables : $absents   version différente : $douteux" -ForegroundColor Cyan
Write-Host "Rapport : $fichierRapport"
Write-Host 'Les mods « introuvables » ne sont simplement pas dans ce dossier (non téléchargés) : ce n''est pas une erreur.'
Write-Host 'Vous pouvez maintenant installer vos mods normalement, dans l''ordre de la build.'
Read-Host 'Entrée pour quitter'
