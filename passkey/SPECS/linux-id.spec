%global debug_package %{nil}
Name:           linux-id
Version:        0.2.6
Release:        1.sysservice%{?dist}
Summary:        Virtual FIDO2 security key using the TPM and a fingerprint reader
License:        MIT AND BSD-3-Clause AND BSD-2-Clause AND Apache-2.0
URL:            https://github.com/matejsmycka/linux-id
Source0:        linux-id-%{version}-vendored.tar.gz
Source1:        linux-id@.service
Source2:        linux-id.sysusers
Source3:        60-linux-id.rules
Source4:        50-linux-id.rules
Patch1:         0001-fprint-user.patch
ExclusiveArch:  x86_64
BuildRequires:  golang
BuildRequires:  systemd-rpm-macros
Requires:       fprintd
Requires:       polkit
Requires:       tpm2-tss

%description
Passkeys whose keys are protected by the TPM and approved by fingerprint. Runs as
its own system user, so ordinary programs get no access to the TPM.
Does nothing until linux-id@USER.service is enabled.

%prep
%autosetup -p1

%build
CGO_ENABLED=0 GOFLAGS=-mod=vendor GOPROXY=off GOTOOLCHAIN=local go build -trimpath -o linux-id .

%check
CGO_ENABLED=0 GOFLAGS=-mod=vendor GOPROXY=off GOTOOLCHAIN=local go test ./...

%install
install -Dpm0755 linux-id %{buildroot}%{_libexecdir}/linux-id
install -Dpm0644 %{SOURCE1} %{buildroot}%{_unitdir}/linux-id@.service
install -Dpm0644 %{SOURCE2} %{buildroot}%{_sysusersdir}/linux-id.conf
install -Dpm0644 %{SOURCE3} %{buildroot}%{_udevrulesdir}/60-linux-id.rules
install -Dpm0644 %{SOURCE4} %{buildroot}%{_datadir}/polkit-1/rules.d/50-linux-id.rules

%preun
%systemd_preun linux-id@*.service

%files
%license LICENSE
%{_libexecdir}/linux-id
%{_unitdir}/linux-id@.service
%{_sysusersdir}/linux-id.conf
%{_udevrulesdir}/60-linux-id.rules
%{_datadir}/polkit-1/rules.d/50-linux-id.rules
