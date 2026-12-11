#!/usr/bin/env bash
set -euo pipefail

target=${1:-all}
case "$target" in
    all|deb|rpm|arch) ;;
    *) echo "Uso: $0 [all|deb|rpm|arch]" >&2; exit 2 ;;
esac
cd "$(dirname "$0")/.."
project=$PWD
version=0.1.3
release=1
source_name=limine-editor-$version
work=$(mktemp -d)
trap 'rm -rf -- "$work"' EXIT
mkdir -p dist "$work/$source_name/packaging"
cp -r assets LICENSE README.md limine_editor.py limine_config.py storage.py "$work/$source_name/"
cp packaging/install-files.sh packaging/limine-editor "$work/$source_name/packaging/"
tar -czf "$work/$source_name.tar.gz" -C "$work" "$source_name"

build_deb() {
    local stage="$work/deb"
    local control="$work/control"
    mkdir -p "$stage" "$control"
    sh packaging/install-files.sh "$stage"
    install -m644 LICENSE "$stage/usr/share/doc/limine-editor/copyright"
    cat > "$control/control" <<CONTROL
Package: limine-editor
Version: $version-$release
Architecture: all
Section: admin
Priority: optional
Maintainer: Julio Ayuso <epdc@msn.com>
Homepage: https://github.com/julioayusoalende-hue/limine-editor
Depends: python3, python3-pyqt5, pkexec | policykit-1, hicolor-icon-theme
Description: Desktop editor for the Limine boot menu
 Edit boot entries and appearance with change review and backups.
CONTROL
    printf '2.0\n' > "$work/debian-binary"
    tar --owner=0 --group=0 -cJf "$work/control.tar.xz" -C "$control" .
    tar --owner=0 --group=0 -cJf "$work/data.tar.xz" -C "$stage" .
    local output="limine-editor_${version}-${release}_all.deb"
    (cd "$work" && ar rcD "$output" debian-binary control.tar.xz data.tar.xz)
    install -m644 "$work/$output" "dist/$output"
}

build_rpm() {
    local topdir="$work/rpm"
    mkdir -p "$topdir/SOURCES" "$topdir/tmp" "$topdir/db"
    cp "$work/$source_name.tar.gz" "$topdir/SOURCES/"
    rpmbuild -bb --define "_topdir $topdir" --define "_tmppath $topdir/tmp" \
        --define "_dbpath $topdir/db" --define "_rpmformat 4" packaging/limine-editor.spec
    install -m644 "$topdir"/RPMS/noarch/*.rpm "$project/dist/"
}

build_arch() {
    cp packaging/PKGBUILD "$work/"
    (cd "$work" && PKGDEST="$work" makepkg --nodeps --noconfirm --clean)
    install -m644 "$work"/limine-editor-*.pkg.tar.* "$project/dist/"
}

failed=0
for format in deb rpm arch; do
    if [[ $target == all || $target == "$format" ]]; then
        tool=ar
        [[ $format == rpm ]] && tool=rpmbuild
        [[ $format == arch ]] && tool=makepkg
        if command -v "$tool" >/dev/null; then
            "build_$format"
        else
            echo "Falta $tool para compilar el paquete $format." >&2
            failed=1
        fi
    fi
done
exit "$failed"
