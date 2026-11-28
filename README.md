# MailProfessionale Cloud — app Android (whitelabel)

App mobile Android per lo **spazio cloud** di MailProfessionale, costruita dai
sorgenti open-source del client Android di Nextcloud e **ri-brandizzata**
(nome, icona, colori, schema URL, server pre-configurato).

Questo repository **non contiene** una copia del codice Nextcloud: contiene solo
l'**overlay di branding** (uno script + gli asset + la configurazione) che viene
applicato sopra una versione *fissata* dell'upstream. Così seguire gli
aggiornamenti upstream resta semplice e la build è riproducibile.

> ℹ️ iOS verrà affrontato in un secondo momento (richiede macOS + Xcode).
> Qui c'è solo Android, distribuibile come **APK diretto (sideload)** senza
> passare dal Play Store.

---

## Cosa produce

Un'app chiamata **MailProfessionale Cloud** con:
- icona e logo propri (gradiente viola→indigo, lettera **M**);
- colore primario **#4f46e5** (lo stesso del tuo server);
- **schema URL** `mailprofessionale://` (per il login tramite QR dal pannello);
- **server bloccato** su `https://calendario.mailprofessionale.com`
  (l'utente non deve digitare nulla);
- nessun riferimento al nome/logo "Nextcloud" nell'app (vincolo marchio);
- `applicationId` `com.mailprofessionale.cloud` → **convive** con l'app
  Nextcloud ufficiale sullo stesso telefono.

Base upstream attuale: **`nextcloud/android` tag `stable-35.0.2`**
(flavor `generic`, senza Google Play Services).

---

## Struttura

```
branding/
  upstream.env          # repo + TAG upstream fissato (il solo punto da cambiare per aggiornare)
  config.env            # tutti i valori del brand (nome, colori, schema, server, link)
  apply-branding.sh     # prepara l'upstream al tag e applica tutto
  patch-resources.py    # modifica setup.xml e applicationId (per nome risorsa, robusto)
  assets/
    generate-icons.py   # rigenera icone/logo dagli asset del brand (Pillow)
    fonts/Inter-Variable.ttf   # font del brand (SIL OFL 1.1, ridistribuibile)
    mark.svg, wordmark.svg     # riferimenti grafici
  overlay/              # file pronti da sovrapporre (icone PNG, background, logo)
.github/workflows/
  build-apk.yml         # build riproducibile dell'APK (debug sempre, release firmato)
docs/
  UPSTREAM-TRACKING.md      # come seguire gli aggiornamenti Nextcloud
  LEGAL-AGPL-TRADEMARK.md   # obblighi di licenza (AGPL) e marchio
  SIGNING-AND-DISTRIBUTION.md  # keystore, firma, distribuzione dell'APK
  PANEL-INTEGRATION.md      # aggancio con il QR del pannello clienti
```

---

## Build rapida

### In cloud (consigliata, nessun PC da attrezzare)
1. Metti questo repo su GitHub (pubblico — vedi obblighi AGPL).
2. Vai su **Actions → build-apk → Run workflow** e scegli `debug`.
3. Scarica l'APK dall'artifact `MailProfessionaleCloud-apk`.
Per l'APK firmato da distribuire scegli `release` dopo aver caricato i secret
del keystore (vedi `docs/SIGNING-AND-DISTRIBUTION.md`).

### In locale (serve JDK 21 + Android SDK)
```bash
./branding/apply-branding.sh            # clona upstream al tag e applica il branding
cd branding/build/nc-android
./gradlew assembleGenericDebug          # APK di prova installabile subito
```
APK in `app/build/outputs/apk/generic/debug/`.

---

## Aggiornare all'ultima versione Nextcloud
Vedi **`docs/UPSTREAM-TRACKING.md`**. In breve: cambia il `TAG` in
`branding/upstream.env`, rilancia `apply-branding.sh`, ricostruisci, prova.

## Licenza
Il codice dell'app resta sotto **AGPL-3.0-or-later** (eredita da Nextcloud).
L'overlay in questo repo è rilasciato con la stessa licenza. Vedi
`docs/LEGAL-AGPL-TRADEMARK.md`.
