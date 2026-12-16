repo_dir := $(abspath $(dir $(lastword $(MAKEFILE_LIST)))/..)
spec ?= $(repo_dir)/carl.spec
outdir ?= $(repo_dir)/results

.PHONY: srpm
srpm:
	@set -eu; \
	command -v curl >/dev/null 2>&1 || dnf -y install /usr/bin/curl; \
	work=$$(mktemp -d); \
	trap 'rm -rf "$$work"' EXIT; \
	mkdir -p "$$work/SOURCES" "$(outdir)"; \
	rpmspec -P "$(spec)" > "$$work/spec"; \
	awk '/^Source[0-9]+:/ { print $$2 }' "$$work/spec" > "$$work/urls"; \
	while IFS= read -r url; do \
		curl --fail --location --silent --show-error --retry 3 \
			--output "$$work/SOURCES/$${url##*/}" "$${url%%#*}"; \
	done < "$$work/urls"; \
	(cd "$$work/SOURCES" && sha256sum --check "$(repo_dir)/.copr/sources.sha256"); \
	rpmbuild -bs --define "_topdir $$work" \
		--define "_srcrpmdir $(abspath $(outdir))" "$(spec)"
