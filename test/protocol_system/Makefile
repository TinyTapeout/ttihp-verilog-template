SIM ?= icarus

TOPLEVEL_LANG = verilog

SRC_DIR = $(CURDIR)/../../src

VERILOG_SOURCES = $(SRC_DIR)/program_loader.v

VERILOG_SOURCES += $(SRC_DIR)/protocol_engine.v

VERILOG_SOURCES += $(SRC_DIR)/timer.v

VERILOG_SOURCES += $(SRC_DIR)/gpio.v

VERILOG_SOURCES += $(SRC_DIR)/uart_tx.v

VERILOG_SOURCES += $(SRC_DIR)/protocol_system.v

VERILOG_SOURCES += $(CURDIR)/tb_protocol_system.v

TOPLEVEL = tb_protocol_system

COCOTB_TEST_MODULES = test_protocol_system

COMPILE_ARGS += -g2012

COMPILE_ARGS += -I$(SRC_DIR)

COCOTB_PLUSARGS += -fst

include $(shell cocotb-config --makefiles)/Makefile.sim
