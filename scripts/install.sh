#!/bin/sh
# Installs the latest dt release into PREFIX (default ~/.local/bin). Needs no admin rights.
set -eu

fail() {
	echo "install: $1" >&2
	exit 1
}

# Everything runs from main, so a download cut off half way does nothing.
main() {
	base=${DT_BASE_URL:-https://github.com/npty/dt/releases/latest/download}
	dir=${PREFIX:-$HOME/.local/bin}
	file=dt-macos-arm64.tar.gz

	[ "$(uname -s)" = Darwin ] || fail "dt runs on macOS only."
	[ "$(sysctl -n hw.optional.arm64 2>/dev/null)" = 1 ] || fail "dt needs a Mac with Apple silicon."
	major=$(sw_vers -productVersion | cut -d. -f1)
	[ "$major" -ge 15 ] || fail "dt needs macOS 15 or later."

	tmp=$(mktemp -d)
	trap 'rm -rf "$tmp"' EXIT
	curl -fsSL "$base/$file" -o "$tmp/$file"
	curl -fsSL "$base/$file.sha256" -o "$tmp/$file.sha256"
	(cd "$tmp" && shasum -a 256 -c "$file.sha256" >/dev/null) ||
		fail "the download is damaged, so nothing was installed."
	tar -xzf "$tmp/$file" -C "$tmp" dt
	mkdir -p "$dir"
	cp "$tmp/dt" "$dir/dt.new"
	mv -f "$dir/dt.new" "$dir/dt"

	echo "Installed dt in $dir"
	case ":$PATH:" in
	*":$dir:"*) echo "Start it with: dt" ;;
	*)
		echo "Start it with: $dir/dt"
		echo "To type just dt, run this once and open a new window:"
		echo "  echo 'export PATH=\"$dir:\$PATH\"' >> ~/.zshrc"
		;;
	esac
	if [ "$major" -lt 26 ] && [ "${TERM_PROGRAM:-}" = Apple_Terminal ]; then
		echo "Colours look wrong in this Terminal before macOS 26. iTerm2 and Ghostty work."
	fi
}

main "$@"
