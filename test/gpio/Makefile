SIM ?= icarus
TOPLEVEL_LANG = verilog
VERILOG_SOURCES = $(CURDIR)/../../src/gpio.v $(CURDIR)/tb_gpio.v
TOPLEVEL = tb_gpio
COCOTB_TEST_MODULES = test_gpio
COMPILE_ARGS += -g2012
COCOTB_PLUSARGS += -fst
include $(shell cocotb-config --makefiles)/Makefile.sim
