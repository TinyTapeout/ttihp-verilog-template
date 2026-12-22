/*
 * Copyright (c) 2026 Jacksparrowoffice
 * SPDX-License-Identifier: Apache-2.0
 *
 * Cycle-accurate, post-silicon programmable protocol processing unit.
 */

`default_nettype none
/* verilator lint_off DECLFILENAME */
/* verilator lint_off UNUSEDSIGNAL */
/* verilator lint_off BLKSEQ */

module tt_um_protocol_emulator (
    input  wire [7:0] ui_in,
    output wire [7:0] uo_out,
    input  wire [7:0] uio_in,
    output wire [7:0] uio_out,
    output wire [7:0] uio_oe,
    input  wire       ena,
    input  wire       clk,
    input  wire       rst_n
);

  localparam [3:0] OP_NOP        = 4'h0;
  localparam [3:0] OP_SET_DIR    = 4'h1;
  localparam [3:0] OP_DRIVE      = 4'h2;
  localparam [3:0] OP_SAMPLE     = 4'h3;
  localparam [3:0] OP_DELAY_LO   = 4'h4;
  localparam [3:0] OP_DELAY_HI   = 4'h5;
  localparam [3:0] OP_WAIT_TIMER = 4'h6;
  localparam [3:0] OP_SHIFT_OUT  = 4'h7;
  localparam [3:0] OP_SHIFT_IN   = 4'h8;
  localparam [3:0] OP_WAIT_EDGE  = 4'h9;
  localparam [3:0] OP_JUMP       = 4'hA;
  localparam [3:0] OP_JNZ        = 4'hB;
  localparam [3:0] OP_CRC8       = 4'hC;
  localparam [3:0] OP_PARITY     = 4'hD;
  localparam [3:0] OP_LOAD_SHIFT = 4'hE;
  localparam [3:0] OP_END        = 4'hF;

  reg [15:0] imem [0:127];
  reg [15:0] pc;
  reg [15:0] shift_reg;
  reg [15:0] timer;
  reg [7:0] crc_reg;
  reg [7:0] drive_reg;
  reg [7:0] dir_reg;
  reg [7:0] prev_uio;
  reg parity_reg;
  reg running;
  reg timer_wait;
  reg edge_wait;
  reg loaded_valid;
  reg prog_busy;

  reg [6:0] load_addr;
  reg [14:0] prog_shift;
  reg [4:0] prog_count;
  reg prog_clk_prev;
  reg prog_en_prev;
  wire prog_clk = ui_in[0];
  wire prog_data = ui_in[1];
  wire prog_enable = ui_in[2];

  integer i;
  wire [7:0] opcode_operand = imem[pc[6:0]][7:0];
  wire [3:0] opcode = imem[pc[6:0]][15:12];
  wire [1:0] wait_edge_type = imem[pc[6:0]][11:10];
  wire [1:0] jnz_type = imem[pc[6:0]][11:10];
  wire [9:0] jump_target = imem[pc[6:0]][9:0];
  wire _unused_ui = |ui_in[7:3];
  wire shift_zero = (shift_reg == 16'b0);
  wire shift_parity = ^shift_reg;
  wire [7:0] crc_next;

  function [7:0] crc8_byte;
    input [7:0] value;
    input [7:0] crc;
    integer bit_i;
    reg [7:0] next_crc;
    begin
      next_crc = crc;
      for (bit_i = 0; bit_i < 8; bit_i = bit_i + 1) begin
        if ((next_crc[7] ^ value[7-bit_i]) != 1'b0)
          next_crc = (next_crc << 1) ^ 8'h07;
        else
          next_crc = next_crc << 1;
      end
      crc8_byte = next_crc;
    end
  endfunction

  assign crc_next = crc8_byte(shift_reg[7:0], crc_reg);

  assign uo_out = {
    crc_reg != 8'h00,
    prog_busy,
    shift_zero,
    parity_reg,
    loaded_valid,
    edge_wait,
    timer_wait,
    running
  };
  assign uio_out = drive_reg;
  assign uio_oe = dir_reg;

  always @(posedge clk or negedge rst_n) begin
    if (!rst_n) begin
      pc <= 16'b0;
      shift_reg <= 16'b0;
      timer <= 16'b0;
      crc_reg <= 8'b0;
      drive_reg <= 8'b0;
      dir_reg <= 8'b0;
      prev_uio <= 8'b0;
      parity_reg <= 1'b0;
      running <= 1'b0;
      timer_wait <= 1'b0;
      edge_wait <= 1'b0;
      loaded_valid <= 1'b0;
      prog_busy <= 1'b0;
      load_addr <= 7'b0;
      prog_shift <= 15'b0;
      prog_count <= 5'b0;
      prog_clk_prev <= 1'b0;
      prog_en_prev <= 1'b0;
      for (i = 0; i < 128; i = i + 1)
        imem[i] = 16'h0000;
    end else begin
      prev_uio <= uio_in;

      if (prog_enable) begin
        prog_busy <= 1'b1;
        if (!prog_clk_prev && prog_clk) begin
          prog_shift <= {prog_shift[13:0], prog_data};
          if (prog_count == 5'd15) begin
            imem[load_addr] <= {prog_shift, prog_data};
            if (load_addr != 7'd127)
              load_addr <= load_addr + 1'b1;
            prog_count <= 5'b0;
            prog_shift <= 15'b0;
            loaded_valid <= 1'b1;
          end else begin
            prog_count <= prog_count + 1'b1;
          end
        end
      end else begin
        prog_busy <= 1'b0;
        if (prog_en_prev && !prog_enable) begin
          pc <= 16'b0;
          shift_reg <= 16'b0;
          crc_reg <= 8'b0;
          parity_reg <= 1'b0;
          timer <= 16'b0;
          timer_wait <= 1'b0;
          edge_wait <= 1'b0;
          running <= ena;
        end
      end

      if (ena && running && !prog_enable) begin
        if (timer_wait) begin
          if (timer == 16'd1) begin
            timer <= 16'b0;
            timer_wait <= 1'b0;
            pc <= pc + 1'b1;
          end else begin
            timer <= timer - 1'b1;
          end
        end else if (edge_wait) begin
          if (((wait_edge_type == 2'b00) &&
               (((uio_in & opcode_operand) &
                 ~(prev_uio & opcode_operand)) != 8'b0)) ||
              ((wait_edge_type == 2'b01) &&
               (((prev_uio & opcode_operand) &
                 ~(uio_in & opcode_operand)) != 8'b0)) ||
              ((wait_edge_type == 2'b10) &&
               (((uio_in ^ prev_uio) & opcode_operand) != 8'b0)) ||
              ((wait_edge_type == 2'b11) &&
               (((uio_in ^ prev_uio) & opcode_operand) != 8'b0))) begin
            edge_wait <= 1'b0;
            pc <= pc + 1'b1;
          end
        end else begin
          case (opcode)
            OP_NOP: pc <= pc + 1'b1;

            OP_SET_DIR: begin
              dir_reg <= opcode_operand;
              pc <= pc + 1'b1;
            end

            OP_DRIVE: begin
              drive_reg <= opcode_operand;
              pc <= pc + 1'b1;
            end

            OP_SAMPLE: begin
              shift_reg <= {8'b0, uio_in & opcode_operand};
              parity_reg <= ^(uio_in & opcode_operand);
              pc <= pc + 1'b1;
            end

            OP_DELAY_LO: begin
              timer[7:0] <= opcode_operand;
              pc <= pc + 1'b1;
            end

            OP_DELAY_HI: begin
              timer[15:8] <= opcode_operand;
              pc <= pc + 1'b1;
            end

            OP_WAIT_TIMER: begin
              if (timer == 16'b0)
                pc <= pc + 1'b1;
              else
                timer_wait <= 1'b1;
            end

            OP_SHIFT_OUT: begin
              drive_reg[0] <= shift_reg[15];
              shift_reg <= {shift_reg[14:0], 1'b0};
              pc <= pc + 1'b1;
            end

            OP_SHIFT_IN: begin
              shift_reg <= {shift_reg[14:0], uio_in[0]};
              pc <= pc + 1'b1;
            end

            OP_WAIT_EDGE: begin
              edge_wait <= 1'b1;
              pc <= pc;
            end

            OP_JUMP: begin
              pc <= {6'b0, jump_target};
            end

            OP_JNZ: begin
              case (jnz_type)
                2'b00: pc <= (!shift_zero) ? {6'b0, jump_target} : pc + 1'b1;
                2'b01: pc <= (shift_zero) ? {6'b0, jump_target} : pc + 1'b1;
                2'b10: pc <= (parity_reg) ? {6'b0, jump_target} : pc + 1'b1;
                default: pc <= (shift_parity) ? {6'b0, jump_target} : pc + 1'b1;
              endcase
            end

            OP_CRC8: begin
              crc_reg <= crc_next;
              pc <= pc + 1'b1;
            end

            OP_PARITY: begin
              parity_reg <= ^shift_reg;
              pc <= pc + 1'b1;
            end

            OP_LOAD_SHIFT: begin
              shift_reg <= {8'b0, opcode_operand};
              pc <= pc + 1'b1;
            end

            OP_END: begin
              running <= 1'b0;
            end

            default: begin
              pc <= pc + 1'b1;
            end
          endcase
        end
      end

      prog_clk_prev <= prog_clk;
      prog_en_prev <= prog_enable;
    end
  end

endmodule
