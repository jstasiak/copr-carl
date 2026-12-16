%global zig_version 0.16.0
%global secp_version 0.6.0
%global sqlite_version 3.51.0
%global sqlite_amalgamation 3510000

Name:           carl
Version:        0.3.2
Release:        1%{?dist}
Summary:        BitTorrent client and daemon with optional Nostr discovery
License:        GPL-2.0-only AND MIT AND blessing
URL:            https://github.com/vincenzopalazzo/carl
Source0:        https://codeload.github.com/vincenzopalazzo/carl/tar.gz/refs/tags/v%{version}#/%{name}-%{version}.tar.gz
Source1:        https://codeload.github.com/bitcoin-core/secp256k1/tar.gz/refs/tags/v%{secp_version}#/secp256k1-%{secp_version}.tar.gz
Source2:        https://www.sqlite.org/2025/sqlite-amalgamation-%{sqlite_amalgamation}.zip
# Keep the release's Zig version across Fedora releases and architectures.
# All toolchains go into the common SRPM. Each build extracts only its own.
Source10:       https://ziglang.org/download/%{zig_version}/zig-x86_64-linux-%{zig_version}.tar.xz
Source11:       https://ziglang.org/download/%{zig_version}/zig-aarch64-linux-%{zig_version}.tar.xz
Source12:       https://ziglang.org/download/%{zig_version}/zig-powerpc64le-linux-%{zig_version}.tar.xz
Source13:       https://ziglang.org/download/%{zig_version}/zig-s390x-linux-%{zig_version}.tar.xz
Source14:       https://ziglang.org/download/%{zig_version}/zig-riscv64-linux-%{zig_version}.tar.xz

ExclusiveArch:  x86_64 aarch64 ppc64le s390x riscv64
BuildRequires:  gcc
BuildRequires:  glibc-devel
BuildRequires:  tar
BuildRequires:  xz
Provides:       bundled(secp256k1) = %{secp_version}
Provides:       bundled(sqlite) = %{sqlite_version}

%ifarch x86_64
%global zig_source %{SOURCE10}
%endif
%ifarch aarch64
%global zig_source %{SOURCE11}
%endif
%ifarch ppc64le
%global zig_source %{SOURCE12}
%endif
%ifarch s390x
%global zig_source %{SOURCE13}
%endif
%ifarch riscv64
%global zig_source %{SOURCE14}
%endif

%global zig_environment export ZIG_GLOBAL_CACHE_DIR="$PWD/.zig-global-cache" ZIG_LOCAL_CACHE_DIR="$PWD/.zig-cache"

%description
Carl is a command-line BitTorrent client and daemon for downloading and
sharing files. It supports proxies, Tor, and I2P. Optional Nostr integration
lets users discover torrents and sync folders across devices.

%prep
%autosetup
mkdir zig-toolchain
tar -xJf "%{zig_source}" -C zig-toolchain --strip-components=1
tar -xOf "%{SOURCE1}" secp256k1-%{secp_version}/COPYING > LICENSE.secp256k1

%build
%{zig_environment}
mkdir -p "$ZIG_GLOBAL_CACHE_DIR/tmp" "$ZIG_LOCAL_CACHE_DIR/tmp"
./zig-toolchain/zig fetch "%{SOURCE1}"
./zig-toolchain/zig fetch "%{SOURCE2}"
./zig-toolchain/zig build --build-id=sha1 -Dcpu=baseline -Doptimize=ReleaseSafe -j%{_smp_build_ncpus}

%install
install -Dpm 0755 zig-out/bin/carl %{buildroot}%{_bindir}/carl

%check
%{zig_environment}
./zig-toolchain/zig build test -Dcpu=baseline -Doptimize=ReleaseSafe -j%{_smp_build_ncpus}
test "$(%{buildroot}%{_bindir}/carl --version)" = "carl %{version}"
%{buildroot}%{_bindir}/carl --help >/dev/null

%files
%license LICENSE LICENSE.secp256k1
%doc README.md
%{_bindir}/carl

%changelog
* Wed Dec 16 2026 Jakub Stasiak <jakub@stasiak.at> - 0.3.2-1
- First packaging attempt for Fedora Copr.
