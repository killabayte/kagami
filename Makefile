FAMILY ?= ..

.PHONY: install uninstall test test-family test-callers publish-site
install:
	@python3 install.py

uninstall:
	@python3 install.py --uninstall

# Offline suite with a simulated Codex.
test:
	@python3 -m unittest discover -s tests -v

# Also check a real reviewed Shogun run and a completed Niten result, from clones next to this one.
test-family:
	@KAGAMI_TEST_SHOGUN="$(abspath $(FAMILY))/shogun/.claude/skills/shogun/shogun.py" \
	KAGAMI_TEST_NITEN="$(abspath $(FAMILY))/niten/skills/niten/scripts/niten.py" \
	python3 -m unittest discover -s tests -v

# Shinobi's suite against this checkout, linked as kagami into a temporary family folder.
# Kurama's suite joins once its simulated Codex sends citations (K16 in improve/IDEAS.md).
test-callers:
	@set -eu; family=$$(mktemp -d); trap 'rm -rf "$$family"' EXIT; \
	for name in shogun niten shinobi; do ln -s "$(abspath $(FAMILY))/$$name" "$$family/$$name"; done; \
	ln -s "$(CURDIR)" "$$family/kagami"; \
	test "$$(cd "$$family/kagami" && pwd -P)" = "$$(pwd -P)"; \
	unset KAGAMI_CODEX KAGAMI_MODEL KAGAMI_EFFORT KAGAMI_NITEN; \
	(cd "$$family/shinobi" && SHINOBI_TEST_SHOGUN="$$family/shogun/.claude/skills/shogun/shogun.py" \
	  SHINOBI_TEST_NITEN="$$family/niten/skills/niten/scripts/niten.py" SHINOBI_TEST_KAGAMI="$$family/kagami" \
	  python3 -m unittest discover -s tests)

# Publish just the committed static files; concurrent updates fail a normal fast-forward push.
publish-site:
	@set -eu; \
	tree=$$(git rev-parse HEAD:site); \
	if git fetch --quiet origin refs/heads/gh-pages 2>/dev/null; then \
	  parent=$$(git rev-parse FETCH_HEAD); \
	  if test "$$tree" = "$$(git rev-parse "$$parent^{tree}")"; then echo "Site is already published."; exit 0; fi; \
	  commit=$$(git commit-tree "$$tree" -p "$$parent" -m "Publish field guide from $$(git rev-parse --short HEAD)"); \
	else \
	  commit=$$(git commit-tree "$$tree" -m "Publish field guide from $$(git rev-parse --short HEAD)"); \
	fi; \
	git push origin "$$commit:refs/heads/gh-pages"
