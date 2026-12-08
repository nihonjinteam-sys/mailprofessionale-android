#!/usr/bin/env bash
# SPDX-License-Identifier: AGPL-3.0-or-later
#
# Applica il branding "MailProfessionale Cloud" a un checkout pulito di
# nextcloud/android (al tag fissato in upstream.env) e lascia l'albero pronto
# per `./gradlew assembleGenericRelease` (o Debug).
#
# Uso:
#   ./apply-branding.sh [DIR_CHECKOUT]
#
#   - senza argomenti: clona (shallow) l'upstream in ./build/nc-android
#   - con DIR_CHECKOUT: usa quel checkout (DEVE essere al tag giusto e pulito;
#                       verra' riportato a stato pulito con `git checkout -- .`)
#
# Idempotente: puo' essere rilanciato; riparte sempre da upstream pulito.
set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck disable=SC1091
source "$HERE/upstream.env"
CONFIG="$HERE/config.env"
OVERLAY="$HERE/overlay"

CHECKOUT="${1:-$HERE/build/nc-android}"

echo "== MailProfessionale Cloud :: branding Android =="
echo "   upstream : $UPSTREAM_REPO @ $UPSTREAM_TAG"
echo "   checkout : $CHECKOUT"
echo

# 1) Procurati il sorgente upstream al tag esatto ---------------------------
if [ ! -d "$CHECKOUT/.git" ]; then
  echo "[1/4] Clono l'upstream (shallow) al tag $UPSTREAM_TAG ..."
  mkdir -p "$(dirname "$CHECKOUT")"
  # core.longpaths serve su Windows (alcuni file di test upstream superano i 260 char)
  git clone -c core.longpaths=true --depth 1 --branch "$UPSTREAM_TAG" --single-branch \
      "$UPSTREAM_REPO" "$CHECKOUT"
else
  echo "[1/4] Checkout esistente: riporto a $UPSTREAM_TAG pulito ..."
  git -C "$CHECKOUT" fetch --depth 1 origin "refs/tags/$UPSTREAM_TAG:refs/tags/$UPSTREAM_TAG" 2>/dev/null || true
  git -C "$CHECKOUT" checkout -f "$UPSTREAM_TAG"
  git -C "$CHECKOUT" checkout -- . 2>/dev/null || true
  git -C "$CHECKOUT" clean -fd app/src/main/res 2>/dev/null || true
fi

# Verifica tag effettivo
ACTUAL="$(git -C "$CHECKOUT" describe --tags --exact-match 2>/dev/null || echo '?')"
if [ "$ACTUAL" != "$UPSTREAM_TAG" ]; then
  echo "   NB: il checkout non e' esattamente a $UPSTREAM_TAG (trovato: $ACTUAL)."
  echo "       Procedo comunque, ma verifica la coerenza."
fi

# 2) Patch delle risorse testuali (setup.xml) e applicationId ---------------
echo "[2/4] Applico le patch alle risorse ..."
python "$HERE/patch-resources.py" "$CHECKOUT" "$CONFIG"

# 3) Sovrappongo gli asset grafici brandizzati ------------------------------
echo "[3/4] Copio gli asset di branding (icone, logo, background) ..."
cp -r "$OVERLAY/." "$CHECKOUT/"

# Rimuovo i file upstream che andrebbero in conflitto con i nostri
#  - logo.xml  -> sostituito da drawable-nodpi/logo.png (stesso nome risorsa "logo")
#  - nextcloud_logo.xml -> logo nell'header del menu laterale; sostituito da
#                          drawable-nodpi/nextcloud_logo.png. E' marchio Nextcloud:
#                          DEVE sparire (glob drawable* per prendere anche -night ecc.)
#  - ic_launcher_foreground.xml -> sostituito dai PNG per densita'
#  - il logo upstream e' sotto licenza marchio Nextcloud: DEVE sparire
rm -f "$CHECKOUT/app/src/main/res/drawable/logo.xml"
rm -f "$CHECKOUT"/app/src/main/res/drawable*/nextcloud_logo.xml
rm -f "$CHECKOUT/app/src/main/res/drawable/ic_launcher_foreground.xml"

# 4) Fatto ------------------------------------------------------------------
echo "[4/4] Branding applicato."
echo
echo "Prossimo passo (serve JDK 21 + Android SDK):"
echo "   cd \"$CHECKOUT\""
echo "   ./gradlew assembleGenericDebug      # APK di prova (non firmato di release)"
echo "   # oppure, per l'APK firmato da distribuire:"
echo "   ./gradlew assembleGenericRelease    # richiede il keystore (vedi docs/SIGNING-AND-DISTRIBUTION.md)"
echo
echo "APK di debug atteso in:"
echo "   $CHECKOUT/app/build/outputs/apk/generic/debug/"
