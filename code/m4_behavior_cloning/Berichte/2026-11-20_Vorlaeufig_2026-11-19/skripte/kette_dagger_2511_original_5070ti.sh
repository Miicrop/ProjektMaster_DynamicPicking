#!/usr/bin/env bash
# DAgger 25.11. nachtrainieren (--init-from, 3000 Schritte, Rezept wie Dokumentation/DAgger-Ablauf.md):
# 1) G2-D:  G2  (G2_licht_langsam_nur_griff)  + 19.11. + DAgger-Fahrten mit G2  (data/G2, ep 54-103; ep 54 lag in G2c)
# 2) G2b-D: G2b (G2b_580_dagger_nur_griff)    + 19.11. + 23.11. + DAgger 23.11. (ohne 0-3)
#           + DAgger-Fahrten mit G2b (Ordner heisst data/G2c, ep 4-53)
# data/G2c/index.json ist eine Kopie von data/G2/index.json (Sitzungsindex ep 0-103; fehlende Ordner
# ueberspringt der Export als "Ordner fehlt").
# Aufruf aus m4_behavior_cloning.
set -u
export PATH="/e/Enviroments/bc_env/Scripts:$PATH"
P="E:/Enviroments/bc_env/Scripts/python.exe"; D=Berichte/2026-11-20_Vorlaeufig_2026-11-19
mkdir -p $D/logs
log() { echo "$(date '+%F %T') $*" | tee -a $D/logs/kette_dagger_2511.log; }
lauf() {  # name dataset checkpoint init_policy export-argumente...
  name=$1 DS=$2 CK=$3 INIT=$4; shift 4
  if [ ! -f $DS/meta/bc_export.json ]; then
    log "Export $name"
    $P tools/export_variante.py --data "$@" --abschneiden-nach 3 --overwrite --out $DS \
      > $D/logs/export_$name.log 2>&1 || { log "Export $name gescheitert"; return 1; }
  fi
  if [ ! -f $CK/policy/bc_policy.json ]; then
    log "Training $name (init $INIT)"
    $P -u apps/train.py --dataset $DS --out $CK --init-from $INIT --steps 3000 --eval-every 1000 \
      --batch-size 128 --num-workers 6 > $D/logs/train_$name.log 2>&1 || { log "Training $name gescheitert"; return 1; }
  fi
  log "$name fertig"
}
lauf G2-D datasets/2026-11-19_dagger2511G2_nur_griff checkpoints/G2-D_449_dagger2511 \
  checkpoints/G2_licht_langsam_nur_griff/policy data/2026-11-19 data/G2
lauf G2b-D datasets/2026-11-19_23_dagger2311_2511_nur_griff checkpoints/G2b-D_669_dagger2511 \
  checkpoints/G2b_580_dagger_nur_griff/policy \
  data/2026-11-19 data/2026-11-23 data/2026-11-23_dagger data/G2c --ohne-episoden data/2026-11-23_dagger=0,1,2,3
log "Kette fertig"
