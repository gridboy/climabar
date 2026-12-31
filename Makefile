APP = build/ClimaBar.app/Contents

$(APP)/MacOS/ClimaBar: Sources/main.swift Sources/clim.py Sources/Info.plist
	mkdir -p $(APP)/MacOS $(APP)/Resources
	cp Sources/Info.plist $(APP)/
	cp Sources/clim.py $(APP)/Resources/
	swiftc -O -target $(shell uname -m)-apple-macosx13.0 Sources/main.swift -o $@
	codesign --force --sign - build/ClimaBar.app

test:
	PYTHONDONTWRITEBYTECODE=1 uv run --no-project --python 3.13 --with-requirements Sources/clim.py python tests/test_clim.py

clean:
	rm -rf build

.PHONY: test clean
