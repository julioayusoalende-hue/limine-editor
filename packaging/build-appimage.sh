#!/usr/bin/env bash
# Build a portable AppImage of Limine Editor.
#
# The AppImage bundles Python, PyQt5 and Qt, so it runs on most desktop
# distributions without installing the package. Build it on an old base
# (Ubuntu 22.04) for the widest compatibility: the AppImage uses the host
# glibc, so a build on a new distribution only runs on newer systems.
#
# Required tools: python3 with PyQt5, qmake (Qt 5), linuxdeploy,
# linuxdeploy-plugin-qt and appimagetool. Pass their locations with
# LINUXDEPLOY, LINUXDEPLOY_PLUGIN_QT and APPIMAGETOOL, or put them on
# PATH. The output is written to dist/limine-editor-<version>-x86_64.AppImage.
#
# The resulting AppImage is for validation and portable use only; the
# native package remains the way to install the application, because the
# dedicated Polkit action (es.limine.editor.manage) only matches the
# installed helper. From the AppImage, privileged access falls back to
# the generic org.freedesktop.policykit.exec action.

set -euo pipefail
# AppImages are run by other users: every file needs to be world-readable.
# (A restrictive umask such as 0007 makes appimagetool fail its checks.)
umask 022
cd "$(dirname "$0")/.."
project=$PWD
version=$(grep '^pkgver=' packaging/PKGBUILD | cut -d= -f2)
work=$(mktemp -d)
trap 'rm -rf -- "$work"' EXIT
appdir="$work/AppDir"
output="dist/limine-editor-$version-x86_64.AppImage"

linuxdeploy=${LINUXDEPLOY:-linuxdeploy}
plugin_qt=${LINUXDEPLOY_PLUGIN_QT:-linuxdeploy-plugin-qt}
appimagetool=${APPIMAGETOOL:-appimagetool}
command -v "$linuxdeploy" >/dev/null || {
    echo "Falta linuxdeploy (LINUXDEPLOY)." >&2; exit 1; }
command -v "$plugin_qt" >/dev/null || {
    echo "Falta linuxdeploy-plugin-qt (LINUXDEPLOY_PLUGIN_QT)." >&2; exit 1; }
command -v "$appimagetool" >/dev/null || {
    echo "Falta appimagetool (APPIMAGETOOL)." >&2; exit 1; }
command -v qmake >/dev/null || { echo "Falta qmake (Qt 5)." >&2; exit 1; }
python3 -c "import PyQt5.QtWidgets" 2>/dev/null || {
    echo "Falta python3-pyqt5." >&2; exit 1; }

pyver=$(python3 -c "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}')")
stdlib="/usr/lib/python$pyver"
pyqt5=$(python3 -c "import PyQt5, os; print(os.path.dirname(PyQt5.__file__))")
python_bin=$(command -v python3)

mkdir -p dist "$appdir/usr/bin" "$appdir/usr/share/limine-editor" \
    "$appdir/usr/share/applications" "$appdir/usr/share/metainfo" \
    "$appdir/usr/share/icons/hicolor/scalable/apps" \
    "$appdir/usr/share/icons/hicolor/128x128/apps" \
    "$appdir/usr/share/polkit-1/actions" \
    "$appdir/usr/lib/python3/dist-packages"

# Application files.
cp limine_editor.py limine_config.py storage.py i18n.py "$appdir/usr/share/limine-editor/"
cp assets/io.github.julioayusoalende_hue.limine-editor.desktop "$appdir/usr/share/applications/"
cp assets/io.github.julioayusoalende_hue.limine-editor.metainfo.xml "$appdir/usr/share/metainfo/"
cp assets/limine-editor.svg "$appdir/usr/share/icons/hicolor/scalable/apps/"
cp assets/limine-editor.png "$appdir/usr/share/icons/hicolor/128x128/apps/"
cp assets/es.limine.editor.policy "$appdir/usr/share/polkit-1/actions/"

# Python standard library and PyQt5 (the bundled interpreter finds them
# through its prefix, which is the AppDir's usr/).
cp -r "$stdlib" "$appdir/usr/lib/"
find "$appdir/usr/lib/python$pyver" -name __pycache__ -type d -exec rm -rf {} + 2>/dev/null || true
rm -rf "$appdir/usr/lib/python$pyver/test" "$appdir/usr/lib/python$pyver"/idlelib \
    "$appdir/usr/lib/python$pyver"/turtledemo 2>/dev/null || true
cp -r "$pyqt5" "$appdir/usr/lib/python3/dist-packages/"
for sip in /usr/lib/python3/dist-packages/sip*; do
    [ -e "$sip" ] && cp -r "$sip" "$appdir/usr/lib/python3/dist-packages/"
done

# Entry point inside the bundle. The AppImage runtime executes AppRun;
# it delegates to this launcher, which also works when invoked directly.
cat > "$appdir/usr/bin/limine-editor" <<'LAUNCHER'
#!/bin/sh
# Entry point inside the AppImage bundle.
here=$(dirname "$(readlink -f "$0")")
appdir=$(dirname "$(dirname "$here")")
export LD_LIBRARY_PATH="$appdir/usr/lib:$appdir/usr/lib/x86_64-linux-gnu${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
export PYTHONPATH="$appdir/usr/lib/python3/dist-packages${PYTHONPATH:+:$PYTHONPATH}"
exec "$appdir/usr/bin/python3" -Es "$appdir/usr/share/limine-editor/limine_editor.py" "$@"
LAUNCHER
chmod 755 "$appdir/usr/bin/limine-editor"
# AppRun source lives outside the AppDir: --custom-apprun copies it in,
# and a source already inside the AppDir would be copied onto itself.
cat > "$work/AppRun" <<'APPRUN'
#!/bin/sh
exec "$(dirname "$(readlink -f "$0")")/usr/bin/limine-editor" "$@"
APPRUN
chmod 755 "$work/AppRun"

# The interpreter is copied under its versioned name; provide the plain
# name the launcher uses (created now so it is inside the AppImage).
python_real=$(basename "$(readlink -f "$python_bin")")
ln -sf "$python_real" "$appdir/usr/bin/python3"

# .DirIcon: appimagetool builds it from a top-level icon named after
# Icon= in the desktop file.
cp assets/limine-editor.png "$appdir/limine-editor.png"

# AppImages are run by other users: every file needs to be world-readable.
# (The repository checkout can carry restrictive modes; cp preserves them.)
chmod -R a+rX "$appdir"

# Version for the AppImage file name.
printf 'X-AppImage-Version=%s\n' "$version" >> "$appdir/usr/share/applications/io.github.julioayusoalende_hue.limine-editor.desktop"

# Bundle the interpreter and Qt. The PyQt5 modules are passed as libraries
# so linuxdeploy traces their Qt dependencies and the Qt plugin deploys
# the matching Qt libraries and plugins. linuxdeploy only deploys here;
# appimagetool packages the AppDir and embeds the update information.
(cd "$work" && LINUXDEPLOY_OUTPUT_VERSION="$version" "$linuxdeploy" --appdir "$appdir" \
    --executable "$python_bin" \
    --library "$pyqt5/QtCore.abi3.so" \
    --library "$pyqt5/QtGui.abi3.so" \
    --library "$pyqt5/QtWidgets.abi3.so" \
    --desktop-file "$appdir/usr/share/applications/io.github.julioayusoalende_hue.limine-editor.desktop" \
    --icon-file "$appdir/usr/share/icons/hicolor/128x128/apps/limine-editor.png" \
    --plugin qt \
    --custom-apprun "$work/AppRun")

# Delta updates: the AppImage embeds the URL of a stable-named .zsync
# file, served by the latest release, so AppImageUpdate can fetch only
# the changed blocks. Only embed it when zsyncmake is available to
# generate the matching .zsync file.
update_info=""
if command -v zsyncmake >/dev/null; then
    update_info="zsync|https://github.com/julioayusoalende-hue/limine-editor/releases/latest/download/limine-editor-x86_64.AppImage.zsync"
fi
appimagetool_args=()
[ -n "$update_info" ] && appimagetool_args=(-u "$update_info")
# appimagetool writes the AppImage next to the AppDir's parent.
(cd "$work" && "$appimagetool" "${appimagetool_args[@]}" "$appdir")

# Move the AppImage to dist/ under the canonical lowercase name.
image=$(ls "$work"/*.AppImage)
install -m755 "$image" "$output"

# Regenerate the .zsync file with the URL of this release's AppImage
# (appimagetool's own copy carries only the bare file name) and publish
# it under the stable name the update information points to.
if command -v zsyncmake >/dev/null; then
    # zsyncmake writes the .zsync file in the current directory.
    (cd dist && zsyncmake -u "https://github.com/julioayusoalende-hue/limine-editor/releases/download/v$version/limine-editor-$version-x86_64.AppImage" "limine-editor-$version-x86_64.AppImage")
    mv "dist/limine-editor-$version-x86_64.AppImage.zsync" "dist/limine-editor-x86_64.AppImage.zsync"
else
    echo "zsyncmake no disponible: sin archivo .zsync." >&2
fi
echo "AppImage: $output ($(stat -c%s "$output") bytes)"
