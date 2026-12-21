`default_nettype none

module program_loader (

    input wire clk,
    input wire rst_n,

    // External programming interface
    input wire serial_data,
    input wire serial_clk,
    input wire load_en,

    // Internal memory interface
    output wire [15:0] prog_data,
    output reg  [4:0]  prog_addr,
    output reg         prog_we,

    output reg         load_full,
    output wire        loading
);

    // Input synchronizers
    reg sclk_meta, sclk_sync, sclk_prev;
    reg data_meta, data_sync;
    reg load_meta, load_sync, load_prev;

    // Instruction assembly
    reg [15:0] shift_reg;
    reg [3:0] bit_count;

    // Rising-edge detection
    wire serial_rise;
    wire load_start;

    assign serial_rise = sclk_sync & ~sclk_prev;
    assign load_start  = load_sync & ~load_prev;

    assign loading = load_sync;

    // Reuse shift register as instruction output
    assign prog_data = shift_reg;

    // Synchronize external inputs
    always @(posedge clk or negedge rst_n) begin

        if (!rst_n) begin

            sclk_meta <= 1'b0;
            sclk_sync <= 1'b0;
            sclk_prev <= 1'b0;

            data_meta <= 1'b0;
            data_sync <= 1'b0;

            load_meta <= 1'b0;
            load_sync <= 1'b0;
            load_prev <= 1'b0;

        end else begin

            sclk_meta <= serial_clk;
            sclk_sync <= sclk_meta;
            sclk_prev <= sclk_sync;

            data_meta <= serial_data;
            data_sync <= data_meta;

            load_meta <= load_en;
            load_sync <= load_meta;
            load_prev <= load_sync;

        end
    end

    // Program loading logic
    always @(posedge clk or negedge rst_n) begin

        if (!rst_n) begin

            shift_reg <= 16'd0;
            bit_count <= 4'd0;
            prog_addr <= 5'd0;
            prog_we   <= 1'b0;
            load_full <= 1'b0;

        end else begin

            // Default: no memory write
            prog_we <= 1'b0;

            // Begin a new programming session
            if (load_start) begin

                shift_reg <= 16'd0;
                bit_count <= 4'd0;
                prog_addr <= 5'd0;
                load_full <= 1'b0;

            end

            // Complete the pending memory write
            else if (prog_we) begin

                if (prog_addr == 5'd31)
                    load_full <= 1'b1;
                else
                    prog_addr <= prog_addr + 5'd1;

            end

            // Receive incoming serial bits
            else if (load_sync &&
                     serial_rise &&
                     !load_full) begin

                shift_reg <= {
                    shift_reg[14:0],
                    data_sync
                };

                if (bit_count == 4'd15) begin

                    bit_count <= 4'd0;
                    prog_we   <= 1'b1;

                end else begin

                    bit_count <= bit_count + 4'd1;

                end

            end

            // Discard incomplete instructions
            else if (!load_sync) begin

                bit_count <= 4'd0;

            end

        end
    end

endmodule

`default_nettype wire
