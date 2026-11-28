# Licenza (AGPL) e marchio Nextcloud — cosa rispettare

Due vincoli separati, entrambi obbligatori. In breve:
1. **AGPL-3.0**: devi pubblicare il codice sorgente modificato.
2. **Marchio Nextcloud**: NON puoi usare il nome "Nextcloud" né il suo logo
   nell'app o nel nome sullo store.

---

## 1) AGPL-3.0-or-later (licenza del codice)

Il client Android di Nextcloud è sotto **AGPL-3.0**. Distribuendo un'app
derivata (anche solo come APK fuori dagli store) devi:

- **Rendere disponibile il sorgente modificato** corrispondente all'APK che
  distribuisci, con la stessa licenza AGPL.
- **Conservare** le intestazioni di copyright e le note di licenza presenti nei
  file (non rimuoverle).
- Dare agli utenti dell'app accesso al sorgente (tipicamente un link).

### Come lo soddisfiamo qui
La "sorgente modificata" è **riproducibile** e composta da due parti pubbliche:
- `nextcloud/android` al tag fissato in `branding/upstream.env` (pubblico);
- l'**overlay** in questo repository (da pubblicare **pubblico** su GitHub).

Con il tag fissato + l'overlay, chiunque può ricostruire esattamente l'APK. Per
essere espliciti:
- Tieni **pubblico** il repo dell'overlay.
- In-app il link al sorgente è già impostato: `setup.xml → sourcecode_url`
  punta a `SOURCECODE_URL` di `config.env`.
  👉 **Aggiorna `SOURCECODE_URL`** con l'URL reale del repo pubblico prima di
  distribuire (ora è un segnaposto `nihonjinteam-sys/mailprofessionale-android`).
- Nella pagina da cui si scarica l'APK, aggiungi una riga tipo:
  *"App basata sul client Android di Nextcloud (AGPL-3.0). Codice sorgente: <link>."*

> Nota: AGPL **non** obbliga a pubblicare il keystore o i secret. Quelli restano
> privati. Va pubblicato il *codice*, non le chiavi di firma.

---

## 2) Marchio "Nextcloud"

Il codice è libero, **il marchio no**. Le linee guida Nextcloud
(https://nextcloud.com/trademarks/) richiedono che un client ri-brandizzato
**non** usi il nome "Nextcloud" né il logo come identità dell'app.

### Cosa abbiamo già tolto/cambiato
- **Nome app** → "MailProfessionale Cloud" (non "Nextcloud").
- **Logo in-app** (`drawable/logo.xml`, marcato come marchio Nextcloud) →
  **rimosso** e sostituito dal wordmark MailProfessionale.
- **Icona di lancio** → mark MailProfessionale (M su gradiente).
- **User-agent** → "MailProfessionale-android" invece di "Nextcloud-android".
- **Nome sullo store/distribuzione** → "MailProfessionale Cloud".

### Cosa è invece LECITO (e corretto) mantenere
- **Attribuzione** del progetto a fini AGPL: dire che l'app è *basata sul client
  Nextcloud* e linkare il sorgente è permesso e dovuto. È diverso dall'usare
  "Nextcloud" come *nome o logo dell'app*.
- Riferimenti tecnici interni non visibili come brand (es. il termine
  "nextcloud" in identificatori di codice) non sono uso del marchio.

### Da controllare prima della pubblicazione
- Nessuna schermata mostra il logo Nextcloud (controllato: `logo.xml` rimosso).
- Nel testo utente non compare "Nextcloud" come nome dell'app. Alcune stringhe
  interne dell'about/crediti possono citare Nextcloud come progetto di origine:
  è attribuzione, non branding — ok. Se vuoi, si possono ripulire le stringhe
  user-facing residue in una passata successiva (vedi nota in UPSTREAM-TRACKING).
- Lo store (quando/se userai Google Play) non deve suggerire un legame ufficiale
  con Nextcloud GmbH.

---

## Riepilogo operativo prima di distribuire
- [ ] Repo overlay **pubblico** su GitHub.
- [ ] `SOURCECODE_URL` aggiornato all'URL reale del repo.
- [ ] Link al sorgente nella pagina di download dell'APK.
- [ ] Verifica a video: niente nome/logo Nextcloud come identità dell'app.
