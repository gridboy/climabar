APP = build/ClimaBar.app/Contents

$(APP)/MacOS/ClimaBar: Sources/main.swift Sources/clim.py Sources/clim.py.lock Sources/Info.plist
	mkdir -p $(APP)/MacOS $(APP)/Resources
	cp Sources/Info.plist $(APP)/
	cp Sources/clim.py Sources/clim.py.lock $(APP)/Resources/
	swiftc -O -target $(shell uname -m)-apple-macosx13.0 Sources/main.swift -o $@
	codesign --force --sign - build/ClimaBar.app

test:
	uv sync --frozen --script Sources/clim.py
	PYTHONDONTWRITEBYTECODE=1 $$(uv python find --script Sources/clim.py) tests/test_clim.py

clean:
	rm -rf build

.PHONY: test clean
