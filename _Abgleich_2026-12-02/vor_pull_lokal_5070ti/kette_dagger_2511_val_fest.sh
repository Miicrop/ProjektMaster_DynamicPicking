#!/usr/bin/env bash
# Wie kette_dagger_2511.sh (Datensaetze von dort), aber mit --val-wie: Val/Train des Startmodells
# bleiben erhalten, nur die neuen DAgger-Fahrten werden aufgeteilt (je 45 Train / 5 Val).
# Die ersten Laeufe ohne --val-wie heissen jetzt *_val_gemischt (Val zu 70 % im Starttraining).
# Aufruf aus m4_behavior_cloning.
set -u
export PATH="/e/Enviroments/bc_env/Scripts:$PATH"
P="E:/Enviroments/bc_env/Scripts/python.exe"; D=Berichte/2026-11-20_Vorlaeufig_2026-11-19
log() { echo "$(date '+%F %T') $*" | tee -a $D/logs/kette_dagger_2511.log; }
lauf() {  # name dataset checkpoint init_checkpoint
  name=$1 DS=$2 CK=$3 INIT=$4
  [ -f $DS/meta/bc_export.json ] || { log "$name: Datensatz $DS fehlt"; return 1; }
  if [ ! -f $CK/policy/bc_policy.json ]; then
    log "Training $name (init $INIT, val wie $INIT)"
    $P -u apps/train.py --dataset $DS --out $CK --init-from $INIT/policy --val-wie $INIT/train_config.json \
      --steps 3000 --eval-every 1000 --batch-size 128 --num-workers 6 \
      > $D/logs/train_$name.log 2>&1 || { log "Training $name gescheitert"; return 1; }
  fi
  log "$name fertig"
}
lauf G2-D_val_fest datasets/2026-11-19_dagger2511G2_nur_griff checkpoints/G2-D_449_dagger2511_val_fest \
  checkpoints/G2_licht_langsam_nur_griff
lauf G2b-D_val_fest datasets/2026-11-19_23_dagger2311_2511_nur_griff checkpoints/G2b-D_669_dagger2511_val_fest \
  checkpoints/G2b_580_dagger_nur_griff
log "Kette val_fest fertig"
