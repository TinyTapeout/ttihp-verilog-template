SIM ?= icarus

TOPLEVEL_LANG = verilog

VERILOG_SOURCES = $(CURDIR)/../../src/protocol_engine.v
VERILOG_SOURCES += $(CURDIR)/tb_protocol_engine.v

TOPLEVEL = tb_protocol_engine

COCOTB_TEST_MODULES = test_protocol_engine

COMPILE_ARGS += -g2012
COMPILE_ARGS += -I$(CURDIR)/../../src

COCOTB_PLUSARGS += -fst

include $(shell cocotb-config --makefiles)/Makefile.sim
