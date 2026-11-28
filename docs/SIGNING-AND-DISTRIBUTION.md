# Firma dell'APK e distribuzione (sideload)

Distribuiamo l'app come **APK scaricabile** (fuori dal Play Store). Perché
l'utente possa installarlo e poi ricevere aggiornamenti "sopra" lo stesso app,
serve **un'unica chiave di firma stabile**, custodita con cura.

---

## 1) Creare il keystore (una volta sola)

Serve `keytool` (incluso in qualsiasi JDK). Sul PC dove lo crei:

```bash
keytool -genkeypair -v \
  -keystore mailprofessionale-cloud.keystore \
  -alias mailprofessionale \
  -keyalg RSA -keysize 4096 -validity 10000 \
  -storetype PKCS12
```

Ti chiede una password e alcuni dati (nome/organizzazione). Annota:
- **password del keystore**
- **alias** (`mailprofessionale`)
- **password della chiave** (puoi usare la stessa del keystore)

> ⚠️ **Custodia critica.** Se perdi questo file o la password, **non potrai più
> aggiornare** l'app sui dispositivi già installati: gli utenti dovrebbero
> disinstallare e reinstallare. Conserva il `.keystore` e le password in un
> posto sicuro e con backup (es. gestore password + copia offline). **Mai**
> dentro il repository.

---

## 2) Firmare

### Opzione A — in CI (consigliata)
Carica i secret nel repo GitHub (**Settings → Secrets and variables → Actions**):

| Secret | Valore |
|---|---|
| `KEYSTORE_B64` | il keystore in base64: `base64 -w0 mailprofessionale-cloud.keystore` |
| `KEYSTORE_PASSWORD` | password del keystore |
| `KEY_ALIAS` | `mailprofessionale` |
| `KEY_PASSWORD` | password della chiave |

Poi **Actions → build-apk → Run workflow → `release`**. Il workflow allinea,
firma con `apksigner` e pubblica `MailProfessionaleCloud-release-signed.apk`
tra gli artifact. (Senza i secret, il workflow `release` salta la firma e
produce solo l'APK non firmato.)

### Opzione B — in locale
Dopo `./gradlew assembleGenericRelease`:
```bash
BT="$ANDROID_SDK_ROOT/build-tools/<versione>"
"$BT/zipalign" -f -p 4 app/build/outputs/apk/generic/release/*-unsigned.apk aligned.apk
"$BT/apksigner" sign --ks mailprofessionale-cloud.keystore \
  --ks-key-alias mailprofessionale --out MailProfessionaleCloud-release.apk aligned.apk
"$BT/apksigner" verify --verbose MailProfessionaleCloud-release.apk
```

---

## 3) Distribuire l'APK

Opzioni, dalla più semplice:

- **Pagina di download sul tuo sito** (es. `https://mailprofessionale.com/app`):
  pubblica l'APK + istruzioni. Aggiungi il link al sorgente (obbligo AGPL).
- **Link diretto nel pannello clienti**, vicino al QR "Connetti l'app mobile".
- **F-Droid / repo F-Droid proprio**: possibile più avanti, aggiornamenti
  automatici per chi lo aggiunge. Richiede setup dedicato.

### Istruzioni per l'utente (installazione sideload)
Su Android, installare un APK fuori dallo store richiede di consentire
"installa app sconosciute" per il browser/file manager usato. Testo pronto:

> 1. Scarica il file **MailProfessionaleCloud.apk**.
> 2. Apri il file: Android chiederà di consentire l'installazione da questa
>    fonte — conferma.
> 3. Installa e apri l'app: il server è già impostato, accedi col QR dal tuo
>    pannello o con le tue credenziali.

### Aggiornamenti
Senza store, gli aggiornamenti non sono automatici: pubblichi il nuovo APK
(firmato con **la stessa chiave**) e l'utente lo installa sopra. L'app Nextcloud
non ha un auto-updater integrato per il sideload; valuta un avviso in-app o una
mail agli utenti quando esce una nuova versione. (Un repo F-Droid risolverebbe
l'auto-update, se in futuro vorrai.)

---

## Nota su `targetSdk` e Play Store (futuro)
Se un domani pubblicherai su Google Play, servirà anche un **AAB** firmato e il
rispetto dei requisiti `targetSdk` del momento. L'attuale base upstream ha
`targetSdk 36` / `compileSdk 37`, in linea coi requisiti recenti. Per ora, per
il sideload, l'APK basta.
