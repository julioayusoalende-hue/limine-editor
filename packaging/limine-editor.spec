Name:           limine-editor
Version:        0.1.12
Release:        1%{?dist}
Summary:        Desktop editor for the Limine boot menu
License:        GPL-3.0-or-later
Source0:        %{name}-%{version}.tar.gz
BuildArch:      noarch
Requires:       python3, python3-qt5-base, polkit, hicolor-icon-theme

%description
Edit Limine boot entries and appearance from a Qt desktop application,
with a change review and a backup before replacing the configuration.

%prep
%setup -q

%install
sh packaging/install-files.sh "%{buildroot}"

%files
%{_bindir}/limine-editor
%{_datadir}/limine-editor/
%{_datadir}/polkit-1/actions/es.limine.editor.policy
%{_datadir}/applications/io.github.julioayusoalende_hue.limine-editor.desktop
%{_datadir}/metainfo/io.github.julioayusoalende_hue.limine-editor.metainfo.xml
%{_datadir}/icons/hicolor/scalable/apps/limine-editor.svg
%{_datadir}/icons/hicolor/128x128/apps/limine-editor.png
%{_docdir}/limine-editor/
%license %{_datadir}/licenses/limine-editor/LICENSE
