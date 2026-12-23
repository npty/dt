# Paths stay relative so the folder may sit under a path with spaces.
BLOOD = ../.toolchain/toolchains/v0.0.19/blood
PREFIX ?= $(HOME)/.local/bin

.PHONY: toolchain build test e2e check run install clean

toolchain:
	@sh scripts/setup-toolchain.sh

build: toolchain
	@mkdir -p bin
	cd src && $(BLOOD) build bdu.main --release -o ../bin/dt

test: toolchain
	cd src && $(BLOOD) test

e2e: build
	python3 -I scripts/e2e.py bin/dt

# `test` alone does not type-check the startup code; `check` also builds and drives the program.
check: test e2e

run: build
	./bin/dt

install: build
	mkdir -p "$(PREFIX)"
	cp bin/dt "$(PREFIX)/dt.new" && mv -f "$(PREFIX)/dt.new" "$(PREFIX)/dt"

clean:
	rm -rf bin src/.blood
