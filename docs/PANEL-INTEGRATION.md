# Aggancio con il pannello clienti (QR "Connetti l'app mobile")

Nel pannello clienti (repo `nihonjinteam-sys/mailprofessionale-website`, branch
`dev`) esiste già la funzione che mostra un QR con un deep-link di login. Oggi
quel deep-link usa lo schema **`nc://`** (app Nextcloud ufficiale). Con l'app
whitelabel lo schema diventa **`mailprofessionale://`**: va aggiornato lì.

## 1) Cambiare lo schema (unica modifica necessaria)

File: `app/api/mailbox-user/nextcloud-app-link/route.ts`

La costante che costruisce il deep-link va da `nc` a `mailprofessionale`. Meglio
renderla **configurabile via env**, così il valore vive in un posto solo:

```ts
// prima:  const scheme = "nc";
const scheme = process.env.NEXTCLOUD_APP_SCHEME ?? "mailprofessionale";
const deepLink = `${scheme}://login/user:${u}&password:${p}&server:${server}`;
```

e in `.env` del frontend:
```
NEXTCLOUD_APP_SCHEME=mailprofessionale
```

> Lo schema **deve** combaciare esattamente con quello compilato nell'app
> (`login_data_own_scheme` = `mailprofessionale`). Se non combaciano, il
> telefono non apre l'app dal QR.

## 2) Ordine dei token: NON serve cambiarlo

La nota di handoff chiedeva se allineare l'ordine `user&password&server` a
quello della doc ufficiale `server&user&password`. **Verificato nel sorgente**
(`AuthenticatorActivity.parseLoginDataUrl`, tag `stable-35.0.2`): il parser fa
`split("&")` e smista **per prefisso** (`user:`, `password:`, `server:`).
👉 **L'ordine è irrilevante.** Il formato attuale del pannello va già bene; non
toccare l'ordine.

Vincoli reali del parser (da rispettare):
- da 1 a 3 elementi separati da `&`, ciascuno `chiave:valore`;
- chiavi ammesse: `user`, `password`, `server`;
- i valori vengono **URL-decodificati** dall'app → se un valore potesse
  contenere `&` o caratteri speciali, **URL-encodalo** lato pannello. (Le
  app-password tipiche sono alfanumeriche, quindi di norma non serve.)

## 3) Transizione / coesistenza

- L'app whitelabel ha `applicationId` diverso (`com.mailprofessionale.cloud`),
  quindi **convive** con l'app Nextcloud ufficiale: i due schemi (`nc://` e
  `mailprofessionale://`) sono indipendenti.
- Se durante la transizione qualche utente ha ancora l'app ufficiale, valuta se
  mostrare il QR con lo schema giusto in base a quale app consigli. In pratica,
  una volta pubblicata l'app whitelabel, il pannello usa solo
  `mailprofessionale://`.

## 4) Quando applicare
Lo schema `mailprofessionale` è **definitivo**. Il pannello può essere aggiornato
anche subito: la modifica è innocua finché l'app non è distribuita (il QR
semplicemente aprirà l'app whitelabel quando sarà installata).

---

### Promemoria per la sessione del pannello
- schema definitivo: **`mailprofessionale`**
- modifica: costante schema in `nextcloud-app-link/route.ts` (meglio via env
  `NEXTCLOUD_APP_SCHEME`)
- ordine token: **lasciare com'è** (il parser è order-independent, verificato)
