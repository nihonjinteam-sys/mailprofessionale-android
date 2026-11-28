# Seguire gli aggiornamenti upstream (Nextcloud Android)

L'app eredita sicurezza e funzioni dal client Android di Nextcloud, che viene
aggiornato spesso. Qui **non** si mantiene un fork con migliaia di modifiche:
si fissa un tag upstream e si applica l'overlay di branding. Aggiornare = cambiare
il tag e ri-applicare.

## Il modello in una frase
> `app brandizzata` = `nextcloud/android @ TAG` + `overlay di branding`

L'unico punto di verità per la versione è `branding/upstream.env`.

## Procedura di aggiornamento (10 minuti)

1. **Guarda le release upstream**
   https://github.com/nextcloud/android/releases
   I tag stabili hanno la forma `stable-XX.Y.Z` (es. l'attuale `stable-35.0.2`).
   Controlla la pagina ~1 volta a settimana / quando esce una release.

2. **Aggiorna il tag**
   In `branding/upstream.env` cambia solo:
   ```
   UPSTREAM_TAG="stable-XX.Y.Z"
   ```

3. **Ri-applica il branding**
   ```bash
   ./branding/apply-branding.sh
   ```
   Lo script riparte sempre da un upstream pulito al nuovo tag, quindi non
   restano residui della versione precedente.

   ⚠️ Se compare `ATTENZIONE: risorse non trovate`, l'upstream ha rinominato o
   spostato qualcosa in `setup.xml` o nel `build.gradle.kts`. Apri
   `branding/patch-resources.py` e adegua i nomi (vedi sotto). È l'unico punto
   che può rompersi tra una versione e l'altra.

4. **Ricostruisci e prova**
   Build (CI o locale), installa l'APK su un telefono di prova e verifica:
   - nome e icona corretti;
   - login via QR dal pannello (schema `mailprofessionale://`);
   - il server è già `calendario.mailprofessionale.com`;
   - sincronizzazione file ok.

5. **Pubblica il sorgente aggiornato** (obbligo AGPL): fai push di questo repo
   con il nuovo `UPSTREAM_TAG`. Vedi `LEGAL-AGPL-TRADEMARK.md`.

## Cosa può cambiare tra versioni
Lo script tocca pochissimi punti, per ridurre la manutenzione:
- **`app/src/main/res/values/setup.xml`** — modificato per *nome della risorsa*
  (es. `login_data_own_scheme`, `app_name`, `enforce_servers`...). Finché il
  nome esiste, la patch funziona anche se cambia la riga.
- **`app/build.gradle.kts`** — solo l'`applicationId` del flavor `generic`.
- **overlay grafico** — icone/logo copiati sopra; nomi file stabili da anni.

Se un aggiornamento aggiunge una nuova chiave di branding utile (es. una nuova
voce in `setup.xml`), valuta se aggiungerla in `patch-resources.py`.

## Controllo rapido dei cambiamenti upstream a setup.xml
Per vedere se l'upstream ha cambiato il file di branding tra due tag:
```bash
git clone --filter=blob:none --no-checkout https://github.com/nextcloud/android.git nc
cd nc
git diff stable-35.0.2 stable-XX.Y.Z -- app/src/main/res/values/setup.xml
```

## Nota sulla sicurezza
Gli aggiornamenti upstream includono patch di sicurezza. Conviene **non restare
indietro di molte versioni**. Un giro settimanale sulla pagina release è
sufficiente; applicare l'aggiornamento richiede pochi minuti più una prova.
