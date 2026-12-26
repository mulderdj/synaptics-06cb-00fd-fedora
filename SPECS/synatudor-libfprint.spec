# LTO breaks the TOD symbol versions at link time (the AUR package disables it too)
%global _lto_cflags %{nil}
%global debug_package %{nil}
%global privlib /usr/lib64/synatudor
# Private copy: never advertise or require it as the system libfprint
%global __provides_exclude_from ^%{privlib}/.*$
%global __requires_exclude ^libfprint-2

Name:           synatudor-libfprint
Version:        1.95.2
Release:        1.tod1%{?dist}
Summary:        Private libfprint with TOD module support for synatudor
License:        LGPL-2.1-or-later AND NIST-PD
URL:            https://gitlab.freedesktop.org/3v1n0/libfprint
Source0:        libfprint-1.95.2+tod1.tar.gz
ExclusiveArch:  x86_64

%description
libfprint 1.95.2+tod1 in a private directory. Fedora's libfprint stays
installed and in use unless synatudor-activate is installed.

%package devel
Summary:        Build files for synatudor (not needed at run time)
Requires:       %{name} = %{version}-%{release}
%description devel
Headers and pkg-config files used only to build synatudor.

%prep
%autosetup -n libfprint-tod

%build
%meson --libdir=%{privlib} --includedir=%{privlib}/include -Ddrivers=virtual_image \
  -Dintrospection=false -Ddoc=false -Dinstalled-tests=false -Dgtk-examples=false \
  -Dudev_rules=disabled -Dudev_hwdb=disabled
%meson_build

%install
%meson_install
rm -rf %{buildroot}/usr/share/metainfo %{buildroot}/usr/lib/udev
mkdir -p %{buildroot}%{privlib}/libfprint-2/tod-1

%files
%license COPYING
%dir %{privlib}
%{privlib}/*.so.*
%dir %{privlib}/libfprint-2
%dir %{privlib}/libfprint-2/tod-1

%files devel
%{privlib}/*.so
%{privlib}/include
%{privlib}/pkgconfig
