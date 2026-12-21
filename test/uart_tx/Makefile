
SIM ?= icarus
TOPLEVEL_LANG = verilog

VERILOG_SOURCES = $(CURDIR)/../../src/uart_tx.v
VERILOG_SOURCES += $(CURDIR)/tb_uart_tx.v

TOPLEVEL = tb_uart_tx
COCOTB_TEST_MODULES = test_uart_tx

COMPILE_ARGS += -g2012
COCOTB_PLUSARGS += -fst

include $(shell cocotb-config --makefiles)/Makefile.sim
