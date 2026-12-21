SIM ?= icarus

TOPLEVEL_LANG = verilog

VERILOG_SOURCES = $(CURDIR)/../../src/program_loader.v

VERILOG_SOURCES += $(CURDIR)/tb_program_loader.v

TOPLEVEL = tb_program_loader

COCOTB_TEST_MODULES = test_program_loader

COMPILE_ARGS += -g2012

COCOTB_PLUSARGS += -fst

include $(shell cocotb-config --makefiles)/Makefile.sim
