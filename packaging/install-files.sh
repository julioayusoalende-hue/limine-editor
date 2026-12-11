#!/bin/sh
set -eu
dest=${1:?Indica el directorio de instalación}
install -Dm755 packaging/limine-editor "$dest/usr/bin/limine-editor"
for file in limine_editor.py limine_config.py storage.py; do
    install -Dm644 "$file" "$dest/usr/share/limine-editor/$file"
done
install -Dm644 assets/limine-editor.desktop "$dest/usr/share/applications/limine-editor.desktop"
install -Dm644 assets/limine-editor.svg "$dest/usr/share/icons/hicolor/scalable/apps/limine-editor.svg"
install -Dm644 assets/limine-editor.png "$dest/usr/share/icons/hicolor/128x128/apps/limine-editor.png"
install -Dm644 README.md "$dest/usr/share/doc/limine-editor/README.md"
install -Dm644 LICENSE "$dest/usr/share/licenses/limine-editor/LICENSE"
