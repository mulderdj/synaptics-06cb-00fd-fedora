%global debug_package %{nil}
# The driver resolves functions in embedded DLLs at run time; keep the build
# the reference ports tested: unstripped, unoptimised, no LTO.
%global __os_install_post %{nil}
%global privlib /usr/lib64/synatudor
%global hostdir /usr/libexec/synatudor
%global __provides_exclude_from ^(%{privlib}|%{hostdir})/.*$
%global __requires_exclude ^(libfprint-2|libtudor)
%global installer_sha d1f3d87dfbee744fa8cdd1d7085724899a2f72a25eaff897d772b3e13cd518d0

Name:           synatudor
Version:        1.0.0
Release:        3.git27393384%{?dist}
Summary:        Experimental Synaptics 06cb:00fd driver host (contains a proprietary driver)
License:        LGPL-2.1-only AND LicenseRef-Proprietary
URL:            https://github.com/Popax21/synaTudor
Source0:        synaTudor-27393384.tar.gz
Source1:        xalc0l0fqu9mwjc0.exe
Source2:        synatudor.te
Source3:        50-synatudor.conf
Patch1:         0001-shutdown-fixes.patch
Patch2:         0002-restart-dead-host.patch
Patch3:         0003-pr80-seccomp-and-verify-rearm.patch
Patch4:         0004-fedora-paths-checksum-memlimit.patch
Patch5:         0005-pr67-fix-timed-waits.patch
Patch6:         0006-pr75-abort-pending-usb-reads.patch
ExclusiveArch:  x86_64
BuildRequires:  synatudor-libfprint-devel
Requires:       synatudor-libfprint%{?_isa}
Requires:       fprintd

%description
Runs Lenovo's Windows driver for the 06cb:00fd reader in a sandboxed process.
Contains Lenovo/Synaptics files: do not redistribute. Inactive until
synatudor-activate is installed.

%package selinux
Summary:        SELinux module for synatudor
BuildArch:      noarch
Requires(post): policycoreutils
Requires(postun): policycoreutils
%description selinux
Lets fprintd and the system bus use the launcher's IPC socket.

%package activate
Summary:        Switch fprintd to synatudor (remove to switch back)
BuildArch:      noarch
Requires:       %{name} = %{version}-%{release}
Requires:       %{name}-selinux = %{version}-%{release}
%description activate
A single systemd drop-in for fprintd.service. Removing this package returns
fprintd to Fedora's libfprint.

%prep
echo "%{installer_sha}  %{SOURCE1}" | sha256sum -c -
%autosetup -n synaTudor -p1

%build
export SYNATUDOR_INSTALLER=%{SOURCE1}
export PKG_CONFIG_PATH=%{privlib}/pkgconfig
unset CFLAGS CXXFLAGS LDFLAGS
meson setup build --prefix=/usr --libdir=/usr/lib64 -DUNMOUNTFS=true
meson compile -C build
checkmodule -M -m -o synatudor.mod %{SOURCE2}
semodule_package -o synatudor.pp -m synatudor.mod

%install
export SYNATUDOR_INSTALLER=%{SOURCE1}
DESTDIR=%{buildroot} meson install -C build --no-rebuild
install -Dpm0644 synatudor.pp %{buildroot}/usr/share/selinux/packages/synatudor.pp
install -Dpm0644 %{SOURCE3} %{buildroot}/usr/lib/systemd/system/fprintd.service.d/50-synatudor.conf

%post selinux
semodule -i /usr/share/selinux/packages/synatudor.pp

%postun selinux
if [ $1 -eq 0 ]; then semodule -r synatudor || :; fi

%files
%license LICENSE
%{hostdir}
%{privlib}/libfprint-2/tod-1/*.so
/usr/lib/systemd/system/tudor-host-launcher.service
/usr/share/dbus-1/system.d/net.reactivated.TudorHostLauncher.conf
/usr/share/dbus-1/system-services/net.reactivated.TudorHostLauncher.service

%files selinux
/usr/share/selinux/packages/synatudor.pp

%files activate
%dir /usr/lib/systemd/system/fprintd.service.d
/usr/lib/systemd/system/fprintd.service.d/50-synatudor.conf
