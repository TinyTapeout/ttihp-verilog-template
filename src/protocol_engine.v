`default_nettype none
`include "isa.vh"

module protocol_engine (
    input  wire        clk,
    input  wire        rst_n,

    // Program loading interface
    input  wire        prog_we,
    input  wire [4:0]  prog_addr,
    input  wire [15:0] prog_data,

    // Execution control
    input  wire        start,
    output reg         running,
    output reg         done,

    output reg         timer_start,
    output reg  [15:0] timer_load_value,
    input  wire        timer_done,

    // GPIO signals
    input  wire [7:0]  gpio_in,
    output reg  [7:0]  gpio_out,
    output reg  [7:0]  gpio_dir
);

    // Instruction memory: 32 instructions
    reg [15:0] imem [0:31];

    // Four general-purpose registers
    reg [7:0] regs [0:3];

    // Program counter
    reg [4:0] pc;
    reg wait_active;

    // Instruction fetch
    wire [15:0] instruction;
    assign instruction = imem[pc];

    // Instruction decoding
    wire [3:0] opcode;
    wire [3:0] operand;
    wire [7:0] immediate;

    assign opcode    = instruction[15:12];
    assign operand   = instruction[11:8];
    assign immediate = instruction[7:0];

    integer i;

    // Program memory loading
    always @(posedge clk) begin
        if (rst_n && prog_we && !running && !start)
            imem[prog_addr] <= prog_data;
    end

    // Execution engine
    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            pc       <= 5'd0;
            running  <= 1'b0;
            done     <= 1'b0;
            gpio_out <= 8'd0;
            gpio_dir <= 8'd0;
            timer_start <= 1'b0;
            timer_load_value <= 16'd0;
            wait_active <= 1'b0;

            for (i = 0; i < 4; i = i + 1)
                regs[i] <= 8'd0;

        end else begin
            done <= 1'b0;
            timer_start <= 1'b0;

            if (!running) begin
                if (start && !prog_we) begin
                    pc      <= 5'd0;
                    running <= 1'b1;
                    wait_active <= 1'b0;
                end
            end else begin
                if (wait_active) begin
                    if (timer_done) begin
                        wait_active <= 1'b0;
                        pc <= pc + 5'd1;
                    end
                end else begin
                    // Default: next instruction
                    pc <= pc + 5'd1;

                    case (opcode)

                    `OP_NOP: begin
                        // No operation
                    end

                    `OP_MOV: begin
                        regs[operand[1:0]]
                            <= immediate;
                    end

                    `OP_SET: begin
                        gpio_out[operand[2:0]]
                            <= immediate[0];
                    end

                    `OP_DIR: begin
                        gpio_dir[operand[2:0]]
                            <= immediate[0];
                    end

                    // IN Rn, GPIOx zero-extends the sampled pin value.
                    `OP_IN: begin
                        regs[operand[1:0]]
                            <= {7'd0, gpio_in[immediate[2:0]]};
                    end

                    // OUT Rn, GPIOx copies register bit 0 to GPIO x.
                    `OP_OUT: begin
                        gpio_out[immediate[2:0]]
                            <= regs[operand[1:0]][0];
                    end

                    // SHIFT Rn, LEFT (0) or RIGHT (1), zero-filling.
                    `OP_SHIFT: begin
                        if (immediate[0])
                            regs[operand[1:0]]
                                <= regs[operand[1:0]] >> 1;
                        else
                            regs[operand[1:0]]
                                <= regs[operand[1:0]] << 1;
                    end

                    `OP_DEC: begin
                        regs[operand[1:0]]
                            <= regs[operand[1:0]] - 8'd1;
                    end

                    // ADD Rd, Rs; the remaining immediate bits are reserved.
                    `OP_ADD: begin
                        regs[operand[1:0]]
                            <= regs[operand[1:0]] + regs[immediate[1:0]];
                    end

                    `OP_TIMER: begin
                        timer_load_value <= {8'd0, immediate};
                    end

                    `OP_WAIT: begin
                        timer_start <= 1'b1;
                        wait_active <= 1'b1;
                        pc <= pc;
                    end

                    `OP_JMP: begin
                        pc <= immediate[4:0];
                    end

                    `OP_JNZ: begin
                        if (regs[operand[1:0]] != 8'd0)
                            pc <= immediate[4:0];
                    end

                    `OP_JMP_PIN: begin
                        if (gpio_in[operand[2:0]])
                            pc <= immediate[4:0];
                    end

                    `OP_HALT: begin
                        running <= 1'b0;
                        done    <= 1'b1;
                        pc      <= pc;
                    end

                    default: begin
                        running <= 1'b0;
                        done    <= 1'b1;
                        pc      <= pc;
                    end

                    endcase
                end
            end
        end
    end

endmodule

`default_nettype wire
