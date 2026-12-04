# Wartet auf G2-D/G2b-D *_val_fest, kopiert sie in den OneDrive-Hochschulordner (ohne rollouts),
# prueft die Hashes, wartet 20 min auf den Upload und faehrt herunter (Anwender 2026-11-26).
$ErrorActionPreference = 'Continue'
$root = 'E:\Projekt\ProjektMaster_DynamicPicking\code\m4_behavior_cloning'
$z = 'F:\Hochschule\OneDrive - Hochschule für angewandte Wissenschaften Kempten\Hochschule\Master\Robotik\Semester 3\Neuer Ordner\checkpoints'
$log = "$root\Berichte\2026-11-20_Vorlaeufig_2026-11-19\logs\kette_dagger_2511.log"
function L($m) { "$(Get-Date -f 'yyyy-MM-dd HH:mm:ss') $m" | Add-Content -Encoding utf8 $log }
$namen = 'G2-D_449_dagger2511_val_fest', 'G2b-D_669_dagger2511_val_fest'
$frist = (Get-Date).AddHours(3)
foreach ($n in $namen) {
  while (-not (Test-Path "$root\checkpoints\$n\policy\bc_policy.json")) {
    if ((Get-Date) -gt $frist) { L "OneDrive: $n nach 3 h nicht fertig -> kein Herunterfahren"; exit 1 }
    Start-Sleep 30
  }
}
Start-Sleep 20
$fehler = 0
foreach ($n in $namen) {
  $ck = "$root\checkpoints\$n"; $dst = "$z\$n"
  robocopy "$ck\policy" "$dst\policy" /E /XD rollouts /R:2 /W:5 /NP /NFL /NDL | Out-Null
  Copy-Item "$ck\train_config.json", "$ck\train_log.csv" $dst -Force
  $bad = @(Get-ChildItem "$ck\policy" -File | ? { -not (Test-Path "$dst\policy\$($_.Name)") -or (Get-FileHash $_.FullName).Hash -ne (Get-FileHash "$dst\policy\$($_.Name)").Hash })
  $fehler += $bad.Count
  L "kopiert nach $dst ($([math]::Round(((Get-ChildItem $dst -Recurse -File | Measure-Object Length -Sum).Sum/1MB),0)) MB, abweichend $($bad.Count))"
}
if ($fehler -gt 0) { L "OneDrive-Kopie fehlerhaft -> kein Herunterfahren"; exit 1 }
L "warte 20 min auf OneDrive-Upload, dann Herunterfahren"
Start-Sleep 1200
L "Herunterfahren"
shutdown /s /t 60 /c "G2-D/G2b-D val_fest fertig - Herunterfahren"
