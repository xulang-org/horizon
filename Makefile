HOST_XU_ROOT ?= $(abspath ../xu)
HOST_XU_BIN := $(HOST_XU_ROOT)/bin/xu
ifeq ($(origin XU), undefined)
ifneq ($(wildcard $(HOST_XU_BIN)),)
XU := $(HOST_XU_BIN)
export XU_ROOT := $(HOST_XU_ROOT)
export XU_STDLIB_ROOT := $(HOST_XU_ROOT)/src
export XUPATH := $(HOST_XU_ROOT)/src
else
XU := xu
endif
endif

UNAME_S := $(shell uname -s 2>/dev/null)
UNAME_M := $(shell uname -m 2>/dev/null)

ifeq ($(OS),Windows_NT)
HOST_BIN := build/horizon.exe
else
HOST_BIN := build/horizon
endif

APP_SRCS := $(shell find . -maxdepth 3 -name '*.xu' ! -path './tests/*' ! -path './examples/*' ! -name '*_test.xu') xu.xun

URL ?= horizon://home
OUT ?= build/screenshot.png

.PHONY: all build run smoke screenshot test ext-test rpc-test rpc-node-test example audit-example verify-version verify-standalone package package-macos-app check macos-arm64 macos-x64 linux-x64 linux-arm64 linux-riscv64 linux-loongarch64 windows-x64 windows-arm64 xuos-x64 xuos-arm64 all-targets clean

all: build

build: $(HOST_BIN)

$(HOST_BIN): $(APP_SRCS)
	@mkdir -p build
	$(XU) build . -o $(HOST_BIN)

run: $(HOST_BIN)
	./$(HOST_BIN) $(URL)

smoke: $(HOST_BIN)
	./$(HOST_BIN) --smoke

screenshot: $(HOST_BIN)
	./$(HOST_BIN) --headless --screenshot $(OUT) $(URL)

test:
	$(XU) run tests/browser_test.xu

ext-test: $(HOST_BIN)
	python3 examples/test_extensions.py --bin $(HOST_BIN)

rpc-test: $(HOST_BIN)
	python3 examples/rpc_client.py --bin $(HOST_BIN)

rpc-node-test: $(HOST_BIN)
	node examples/rpc_client.mjs --bin $(HOST_BIN)

example:
	$(XU) run examples/embed_webview.xu

audit-example:
	$(XU) run examples/headless_audit.xu

verify-version:
	python3 scripts/check_version.py

package: $(HOST_BIN)
	python3 scripts/package.py --target host --bin $(HOST_BIN) --archive

package-macos-app: $(HOST_BIN)
	python3 scripts/package.py --target host --bin $(HOST_BIN) --macos-app

verify-standalone:
	@rm -rf /tmp/horizon_standalone_verify && mkdir -p /tmp/horizon_standalone_verify
	@rsync -a --exclude='.git' --exclude='build' . /tmp/horizon_standalone_verify/
	@cd /tmp/horizon_standalone_verify && \
	for t in macos-arm64 macos-x64 linux-x64 linux-arm64 linux-riscv64 linux-loongarch64 windows-x64 windows-arm64 xuos-x64 xuos-arm64; do \
		echo "=== standalone $$t ==="; \
		$(XU) check --target=$$t . || { rm -rf /tmp/horizon_standalone_verify; exit 1; }; \
	done
	@rm -rf /tmp/horizon_standalone_verify
	@echo "PASS: standalone 10-target check clean"

check:
	$(XU) check --target=macos-arm64 .
	$(XU) check --target=macos-x64 .
	$(XU) check --target=linux-x64 .
	$(XU) check --target=linux-arm64 .
	$(XU) check --target=linux-riscv64 .
	$(XU) check --target=linux-loongarch64 .
	$(XU) check --target=windows-x64 .
	$(XU) check --target=windows-arm64 .
	$(XU) check --target=xuos-x64 .
	$(XU) check --target=xuos-arm64 .

macos-arm64: build/horizon-macos-arm64
build/horizon-macos-arm64: $(APP_SRCS)
	@mkdir -p build
	$(XU) build --target=macos-arm64 . -o $@

macos-x64: build/horizon-macos-x64
build/horizon-macos-x64: $(APP_SRCS)
	@mkdir -p build
	$(XU) build --target=macos-x64 . -o $@

linux-x64: build/horizon-linux-x64
build/horizon-linux-x64: $(APP_SRCS)
	@mkdir -p build
	$(XU) build --target=linux-x64 . -o $@

linux-arm64: build/horizon-linux-arm64
build/horizon-linux-arm64: $(APP_SRCS)
	@mkdir -p build
	$(XU) build --target=linux-arm64 . -o $@

linux-riscv64: build/horizon-linux-riscv64
build/horizon-linux-riscv64: $(APP_SRCS)
	@mkdir -p build
	$(XU) build --target=linux-riscv64 . -o $@

linux-loongarch64: build/horizon-linux-loongarch64
build/horizon-linux-loongarch64: $(APP_SRCS)
	@mkdir -p build
	$(XU) build --target=linux-loongarch64 . -o $@

windows-x64: build/horizon-windows-x64.exe
build/horizon-windows-x64.exe: $(APP_SRCS)
	@mkdir -p build
	$(XU) build --target=windows-x64 . -o $@

windows-arm64: build/horizon-windows-arm64.exe
build/horizon-windows-arm64.exe: $(APP_SRCS)
	@mkdir -p build
	$(XU) build --target=windows-arm64 . -o $@

xuos-x64: build/horizon.xex
build/horizon.xex: $(APP_SRCS)
	@mkdir -p build
	$(XU) build --target=xuos-x64 . -o $@

xuos-arm64: build/horizon-arm64.xex
build/horizon-arm64.xex: $(APP_SRCS)
	@mkdir -p build
	$(XU) build --target=xuos-arm64 . -o $@

all-targets: macos-arm64 macos-x64 linux-x64 linux-arm64 linux-riscv64 linux-loongarch64 windows-x64 windows-arm64 xuos-x64 xuos-arm64

clean:
	rm -rf build

.PHONY: site site-serve
site:
	python3 ../xulang-org/site-kit/build.py --repo . --output site/dist
site-serve: site
	python3 -m http.server 8090 --bind 127.0.0.1 --directory site/dist
