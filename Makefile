# Paths stay relative so the folder may sit under a path with spaces.
BLOOD = ../.toolchain/toolchains/v0.0.19/blood
PREFIX ?= $(HOME)/.local/bin

.PHONY: help toolchain build test lint e2e check run install uninstall dist demo clean

help: ## List the targets
	@grep -E '^[a-z0-9]+:.*## ' $(MAKEFILE_LIST) | awk -F':.*## ' '{printf "  make %-10s %s\n", $$1, $$2}'

toolchain: ## Fetch the pinned Blood toolchain and packages
	@sh scripts/setup-toolchain.sh
	@cd src && $(BLOOD) pkg fetch

build: toolchain ## Release build at bin/dt
	@mkdir -p bin
	@rm -f bin/dt
	cd src && $(BLOOD) build dt.main --release -o ../bin/dt

test: toolchain ## Unit tests
	cd src && $(BLOOD) test

lint: toolchain ## Blood's linter
	cd src && $(BLOOD) lint .

e2e: build ## Drive bin/dt against a throwaway home folder
	python3 -I scripts/e2e.py bin/dt

# `test` alone does not type-check the startup code, hence the build behind `e2e`.
check: test lint e2e ## Everything that must pass before a change is done

run: build ## Build and run
	./bin/dt

install: build ## Put dt in PREFIX (default ~/.local/bin)
	mkdir -p "$(PREFIX)"
	cp bin/dt "$(PREFIX)/dt.new" && mv -f "$(PREFIX)/dt.new" "$(PREFIX)/dt"

uninstall: ## Remove dt and its saved lists
	rm -f "$(PREFIX)/dt"
	rm -rf "$(HOME)/Library/Caches/dt"

dist: build ## Package the release download into dist/
	@rm -rf dist && mkdir -p dist
	tar -czf dist/dt-macos-arm64.tar.gz -C bin dt -C .. LICENSE
	cd dist && shasum -a 256 dt-macos-arm64.tar.gz > dt-macos-arm64.tar.gz.sha256

demo: build ## Re-record the screenshots and demo GIF (needs ffmpeg)
	python3 -I scripts/demo.py bin/dt docs/media

clean: ## Remove build output and caches
	rm -rf bin dist src/.blood
