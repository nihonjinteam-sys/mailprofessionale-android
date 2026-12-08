#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later
"""
Applica il branding MailProfessionale Cloud a un checkout pulito di
nextcloud/android (al tag fissato in upstream.env).

Modifica, in modo mirato e per NOME della risorsa (robusto tra versioni):
  - app/src/main/res/values/setup.xml   (il file centrale di branding)
  - app/build.gradle.kts                (applicationId del flavor 'generic' +
                                         versionBuild, da config.env VERSION_BUILD)
  - app/src/main/AndroidManifest.xml    (aggiunge lo schema nc:// accanto al nostro,
                                         cosi' l'app apre ANCHE il QR/login-flow nativo
                                         di Nextcloud, che usa sempre nc://)

Uso:  python patch-resources.py <checkout_dir> <config.env>
"""
import os
import re
import shlex
import sys

def parse_env(path):
    """Legge un file in stile shell KEY="value"  # commento.
    Gestisce correttamente i commenti inline e i valori che contengono '#'
    (es. i colori esadecimali, quando racchiusi tra virgolette)."""
    cfg = {}
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, v = line.split("=", 1)
            try:
                toks = shlex.split(v, comments=True)
            except ValueError:
                toks = [v.strip().strip('"').strip("'")]
            cfg[k.strip()] = toks[0] if toks else ""
    return cfg

def set_resource(xml, tag, name, value):
    """Sostituisce il contenuto di <tag name="name">...</tag>. Ritorna (xml, ok)."""
    pat = re.compile(
        r'(<%s\b[^>]*\bname="%s"[^>]*>)(.*?)(</%s>)' % (tag, re.escape(name), tag),
        re.DOTALL,
    )
    new, n = pat.subn(lambda m: m.group(1) + value + m.group(3), xml)
    if n == 0:
        # forma self-closing con default? molto rara qui; segnala
        return xml, False
    return new, True

def patch_setup_xml(path, cfg):
    with open(path, encoding="utf-8") as fh:
        xml = fh.read()

    base = cfg["AUTHORITY_BASE"]
    enforce = (
        '[{\\"name\\":\\"%s\\",\\"url\\":\\"%s\\"}]'
        % (cfg["SERVER_LABEL"], cfg["SERVER_URL"])
    )

    strings = {
        "app_name": cfg["APP_NAME"],
        "account_type": cfg["ACCOUNT_TYPE"],
        "authority": base,
        "users_and_groups_search_authority": base + ".providers.UsersAndGroupsSearchProvider",
        "users_and_groups_share_with": base + ".providers.UsersAndGroupsSearchProvider.action.SHARE_WITH",
        "document_provider_authority": base + ".documents",
        "file_provider_authority": base + ".files",
        "image_cache_provider_authority": base + ".imageCache.provider",
        "db_file": cfg["DB_NAME"] + ".db",
        "db_name": cfg["DB_NAME"],
        "data_folder": cfg["DATA_FOLDER"],
        "default_display_name_for_root_folder": cfg["ROOT_FOLDER_NAME"],
        "nextcloud_user_agent": "Mozilla/5.0 (Android) MailProfessionale-android/%1$s%2$s",
        "office_user_agent": "Mozilla/5.0 (Android %1$s) Mobile MailProfessionale-android/%2$s",
        "name_for_branded_user_agent": cfg["BRANDED_UA_NAME"],
        "login_data_own_scheme": cfg["URL_SCHEME"],
        "provider_registration_server": "",
        "url_help": cfg["URL_HELP"],
        "privacy_url": cfg["PRIVACY_URL"],
        "sourcecode_url": cfg["SOURCECODE_URL"],
        "license_url": "https://www.gnu.org/licenses/agpl-3.0.html",
        "url_app_download": cfg.get("APP_DOWNLOAD_URL", ""),
        "url_server_install": "",
        "osm_geocoder_contact": cfg.get("OSM_CONTACT", ""),
        "enforce_servers": enforce,
        "suggested_server": cfg["SERVER_URL"],
        "splashScreenBold": cfg.get("SPLASH_BOLD", ""),
        "splashScreenNormal": cfg.get("SPLASH_NORMAL", ""),
        "mail_logger": "",
    }
    colors = {
        "primary": cfg["COLOR_PRIMARY"],
        "primary_dark": cfg["COLOR_PRIMARY_DARK"],
        "color_accent": cfg["COLOR_ACCENT"],
    }
    bools = {
        "is_branded_client": "true",
        "show_server_url_input": "false",
        "show_provider_or_own_installation": "false",
        "show_whats_new": "false",
        "participate_enabled": "false",
        "recommend_enabled": "false",
        "imprint_enabled": "false",
    }

    missing = []
    for name, val in strings.items():
        xml, ok = set_resource(xml, "string", name, val)
        if not ok:
            missing.append("string:" + name)
    for name, val in colors.items():
        xml, ok = set_resource(xml, "color", name, val)
        if not ok:
            missing.append("color:" + name)
    for name, val in bools.items():
        xml, ok = set_resource(xml, "bool", name, val)
        if not ok:
            missing.append("bool:" + name)

    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(xml)

    if missing:
        print("  ATTENZIONE: risorse non trovate (upstream cambiato?):", ", ".join(missing))
    else:
        print("  setup.xml: tutte le risorse aggiornate")
    return not missing

def patch_build_gradle(path, cfg):
    with open(path, encoding="utf-8") as fh:
        txt = fh.read()
    pat = re.compile(
        r'(register\("generic"\)\s*\{[^}]*?applicationId\s*=\s*")[^"]*(")',
        re.DOTALL,
    )
    new, n = pat.subn(lambda m: m.group(1) + cfg["APPLICATION_ID"] + m.group(2), txt)
    if n != 1:
        print("  ATTENZIONE: applicationId del flavor 'generic' non trovato (n=%d)" % n)
        return False
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(new)
    print("  build.gradle.kts: applicationId 'generic' ->", cfg["APPLICATION_ID"])
    return True

def patch_version_build(path, cfg):
    """Sovrascrive 'val versionBuild = N' in build.gradle.kts col valore
    VERSION_BUILD da config.env, cosi' da poter ripubblicare una nuova build
    con versionCode piu' alto senza aspettare un nuovo tag upstream.
    Se VERSION_BUILD non e' impostato, lascia invariato il valore upstream."""
    vb = cfg.get("VERSION_BUILD", "").strip()
    if not vb:
        print("  build.gradle.kts: VERSION_BUILD non impostato, versionBuild upstream invariato")
        return True
    with open(path, encoding="utf-8") as fh:
        txt = fh.read()
    pat = re.compile(r'(\bval\s+versionBuild\s*=\s*)\d+')
    new, n = pat.subn(lambda m: m.group(1) + vb, txt, count=1)
    if n != 1:
        print("  ATTENZIONE: 'val versionBuild = N' non trovato (n=%d) (upstream cambiato?)" % n)
        return False
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(new)
    print("  build.gradle.kts: versionBuild ->", vb)
    return True

def patch_manifest(path):
    """Aggiunge <data android:scheme="nc" /> all'intent-filter di login
    (quello che usa @string/login_data_own_scheme), senza rimuovere il nostro
    schema. Cosi' l'app risponde SIA a mailprofessionale:// (QR del pannello) SIA
    a nc:// (QR 'Scan to log in' e login-flow nativi di Nextcloud, hardcodati a nc)."""
    with open(path, encoding="utf-8") as fh:
        xml = fh.read()

    if re.search(r'android:scheme="nc"', xml):
        print("  AndroidManifest.xml: schema nc:// gia' presente")
        return True

    # Trova ogni <data ... android:scheme="@string/login_data_own_scheme" ... />
    # (anche su piu' righe) e inserisce subito dopo un <data android:scheme="nc" />.
    pat = re.compile(
        r'(<data\b[^>]*android:scheme="@string/login_data_own_scheme"[^>]*/>)'
    )
    new, n = pat.subn(
        lambda m: m.group(1) + '\n                <data android:host="login" android:scheme="nc" />',
        xml,
    )
    if n == 0:
        print("  ATTENZIONE: intent-filter di login (login_data_own_scheme) non "
              "trovato nel manifest: schema nc:// NON aggiunto (upstream cambiato?)")
        return False

    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(new)
    print("  AndroidManifest.xml: aggiunto schema nc:// (x%d) accanto a mailprofessionale://" % n)
    return True

def main():
    if len(sys.argv) != 3:
        print("Uso: python patch-resources.py <checkout_dir> <config.env>")
        sys.exit(2)
    checkout, config = sys.argv[1], sys.argv[2]
    cfg = parse_env(config)

    setup = os.path.join(checkout, "app", "src", "main", "res", "values", "setup.xml")
    gradle = os.path.join(checkout, "app", "build.gradle.kts")
    manifest = os.path.join(checkout, "app", "src", "main", "AndroidManifest.xml")
    for p in (setup, gradle, manifest):
        if not os.path.isfile(p):
            print("ERRORE: file non trovato:", p)
            sys.exit(1)

    print("Patch risorse:")
    ok1 = patch_setup_xml(setup, cfg)
    ok2 = patch_build_gradle(gradle, cfg)
    ok2b = patch_version_build(gradle, cfg)
    ok3 = patch_manifest(manifest)
    if not (ok1 and ok2 and ok2b and ok3):
        print("Patch completata con avvisi: controlla sopra.")
        sys.exit(3)
    print("Patch risorse completata.")

if __name__ == "__main__":
    main()
