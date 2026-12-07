#!/usr/bin/env python3
"""Personalização NetX Remote sobre o RustDesk. Roda na raiz do repositório,
com o submódulo libs/hbb_common já baixado. Falha se alguma troca não casar."""
import os
import shutil
import sys

SERVER = "rust.netx.dev.br"
PUB_KEY = "JTFWo6dj4XYAiUulWNRDR1jAAY+ggl1sOdO74zaqMXA="
APP_NAME = "NetXRemote"          # sem espaço: o instalador monta comandos de registro com o nome
DESCRIPTION = "NetX Remote"
COMPANY = "NetX"

# Vale sempre e o usuário não muda.
OVERWRITE = {
    "access-mode": "full",       # teclado, área de transferência, arquivos, áudio etc. ligados
}
# Valor inicial; o usuário pode mudar.
DEFAULT = {
    "allow-remote-config-modification": "Y",
}
# Opções de interface do cliente personalizado.
BUILTIN = {
    "hide-server-settings": "Y",  # servidor e chave ficam os embutidos
}


def sub(path, old, new, count=1):
    with open(path, encoding="utf-8") as f:
        text = f.read()
    found = text.count(old)
    if found != count:
        sys.exit(f"ERRO {path}: esperava {count} ocorrencia(s) de {old!r}, achei {found}")
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(text.replace(old, new))
    print(f"ok  {path}: {old[:60]!r}")


def rust_map(d):
    items = ", ".join(f'("{k}".to_owned(), "{v}".to_owned())' for k, v in d.items())
    return f"RwLock::new(HashMap::from([{items}]))"


cfg = "libs/hbb_common/src/config.rs"
sub(cfg, '&["rs-ny.rustdesk.com"]', f'&["{SERVER}"]')
sub(cfg, 'RS_PUB_KEY: &str = "OeVuKk5nlHiXp+APNn0Y3pC1Iwpwn44JGqrQCsWqmBw="',
    f'RS_PUB_KEY: &str = "{PUB_KEY}"')
sub(cfg, 'APP_NAME: RwLock<String> = RwLock::new("RustDesk".to_owned())',
    f'APP_NAME: RwLock<String> = RwLock::new("{APP_NAME}".to_owned())')
for name, d in (("DEFAULT_SETTINGS", DEFAULT), ("OVERWRITE_SETTINGS", OVERWRITE),
                ("BUILTIN_SETTINGS", BUILTIN)):
    sub(cfg, f"pub static ref {name}: RwLock<HashMap<String, String>> = Default::default();",
        f"pub static ref {name}: RwLock<HashMap<String, String>> = {rust_map(d)};")

for toml in ("Cargo.toml", "libs/portable/Cargo.toml"):
    sub(toml, 'description = "RustDesk Remote Desktop"', f'description = "{DESCRIPTION}"')
    sub(toml, 'ProductName = "RustDesk"', f'ProductName = "{DESCRIPTION}"')
    sub(toml, 'FileDescription = "RustDesk Remote Desktop"', f'FileDescription = "{DESCRIPTION}"')

sub("libs/portable/src/main.rs", 'const APP_PREFIX: &str = "rustdesk";',
    'const APP_PREFIX: &str = "netxremote";')

rc = "flutter/windows/runner/Runner.rc"
sub(rc, 'VALUE "FileDescription", "RustDesk Remote Desktop"', f'VALUE "FileDescription", "{DESCRIPTION}"')
sub(rc, 'VALUE "ProductName", "RustDesk"', f'VALUE "ProductName", "{DESCRIPTION}"')

# Ícones gerados pelo job "icons" do workflow (pasta passada como argumento).
icons = sys.argv[1] if len(sys.argv) > 1 else None
if icons:
    targets = {
        "icon.ico": ["res/icon.ico", "res/tray-icon.ico", "flutter/windows/runner/resources/app_icon.ico"],
        "icon-1024.png": ["res/icon.png"],
        "icon-32.png": ["res/32x32.png"],
        "icon-64.png": ["res/64x64.png"],
        "icon-128.png": ["res/128x128.png"],
        "icon-256.png": ["res/128x128@2x.png"],
        "icon.svg": ["flutter/assets/icon.svg"],
    }
    for src, dsts in targets.items():
        s = os.path.join(icons, src)
        if not os.path.isfile(s):
            sys.exit(f"ERRO: icone ausente {s}")
        for d in dsts:
            if not os.path.isfile(d):
                sys.exit(f"ERRO: destino de icone nao existe {d}")
            shutil.copyfile(s, d)
            print(f"ok  {d} <- {src}")
print("Personalizacao NetX Remote aplicada.")
