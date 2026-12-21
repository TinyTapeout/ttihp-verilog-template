SIM ?= icarus
TOPLEVEL_LANG = verilog
VERILOG_SOURCES = $(CURDIR)/../../src/timer.v $(CURDIR)/tb_timer.v
TOPLEVEL = tb_timer
COCOTB_TEST_MODULES = test_timer
COMPILE_ARGS += -g2012
COCOTB_PLUSARGS += -fst
include $(shell cocotb-config --makefiles)/Makefile.sim
