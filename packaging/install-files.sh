#!/bin/sh
set -eu
dest=${1:?Indica el directorio de instalación}
install -Dm755 packaging/limine-editor "$dest/usr/bin/limine-editor"
for file in limine_editor.py limine_config.py i18n.py; do
    install -Dm644 "$file" "$dest/usr/share/limine-editor/$file"
done
# storage.py is the privileged helper: pkexec runs it directly through its
# #!/usr/bin/python3 -I shebang and matches the es.limine.editor.manage
# Polkit action by this path.
install -Dm755 storage.py "$dest/usr/share/limine-editor/storage.py"
install -Dm644 assets/es.limine.editor.policy "$dest/usr/share/polkit-1/actions/es.limine.editor.policy"
install -Dm644 assets/io.github.julioayusoalende_hue.limine-editor.desktop "$dest/usr/share/applications/io.github.julioayusoalende_hue.limine-editor.desktop"
install -Dm644 assets/io.github.julioayusoalende_hue.limine-editor.metainfo.xml "$dest/usr/share/metainfo/io.github.julioayusoalende_hue.limine-editor.metainfo.xml"
install -Dm644 assets/limine-editor.svg "$dest/usr/share/icons/hicolor/scalable/apps/limine-editor.svg"
install -Dm644 assets/limine-editor.png "$dest/usr/share/icons/hicolor/128x128/apps/limine-editor.png"
install -Dm644 README.md "$dest/usr/share/doc/limine-editor/README.md"
install -Dm644 LICENSE "$dest/usr/share/licenses/limine-editor/LICENSE"
