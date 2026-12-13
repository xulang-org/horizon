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

APP_SRCS := $(shell find . -maxdepth 3 -name '*.xu' ! -path './tests/*' ! -name '*_test.xu') xu.xun
HOST_XUOS_ROOT ?= $(abspath ../xuos)
XUOS_SYS_SRCS := $(wildcard $(HOST_XUOS_ROOT)/sys/*.xu)

URL ?= horizon://home
OUT ?= build/screenshot.png

.PHONY: all build run smoke screenshot test check macos-arm64 macos-x64 linux-x64 windows-x64 xuos-x64 xuos-arm64 all-targets clean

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

check:
	$(XU) check --target=macos-arm64 .
	$(XU) check --target=macos-x64 .
	$(XU) check --target=linux-x64 .
	$(XU) check --target=windows-x64 .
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

windows-x64: build/horizon-windows-x64.exe
build/horizon-windows-x64.exe: $(APP_SRCS)
	@mkdir -p build
	$(XU) build --target=windows-x64 . -o $@

xuos-x64: build/horizon.xex
build/horizon.xex: $(APP_SRCS) $(XUOS_SYS_SRCS)
	@mkdir -p build
	$(XU) build --target=xuos-x64 . -o $@

xuos-arm64: build/horizon-arm64.xex
build/horizon-arm64.xex: $(APP_SRCS) $(XUOS_SYS_SRCS)
	@mkdir -p build
	$(XU) build --target=xuos-arm64 . -o $@

all-targets: macos-arm64 macos-x64 linux-x64 windows-x64 xuos-x64 xuos-arm64

clean:
	rm -rf build
