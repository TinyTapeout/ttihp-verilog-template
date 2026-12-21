
`default_nettype none

module uart_tx #(
    parameter integer CLKS_PER_BIT = 5208
)(
    input  wire       clk,
    input  wire       rst_n,

    input  wire       tx_start,
    input  wire [7:0] tx_data,

    output reg        tx,
    output wire       busy,
    output reg        done
);

    // Counter width is automatically selected
    localparam integer COUNT_WIDTH =
        (CLKS_PER_BIT <= 1) ? 1 : $clog2(CLKS_PER_BIT);

    // FSM states
    localparam IDLE  = 2'b00;
    localparam START = 2'b01;
    localparam DATA  = 2'b10;
    localparam STOP  = 2'b11;

    reg [1:0] state;
    reg [COUNT_WIDTH-1:0] baud_count;
    reg [2:0] bit_count;
    reg [7:0] shift_reg;

    wire baud_tick;
    assign baud_tick = (baud_count == CLKS_PER_BIT - 1);

    assign busy = (state != IDLE);

    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            state      <= IDLE;
            tx         <= 1'b1;
            done       <= 1'b0;
            baud_count <= 0;
            bit_count  <= 0;
            shift_reg  <= 0;
        end
        else begin
            done <= 1'b0;

            case (state)

                IDLE: begin
                    tx         <= 1'b1;
                    baud_count <= 0;
                    bit_count  <= 0;

                    if (tx_start) begin
                        shift_reg <= tx_data;
                        tx        <= 1'b0;
                        state     <= START;
                    end
                end

                START: begin
                    if (baud_tick) begin
                        baud_count <= 0;
                        tx         <= shift_reg[0];
                        state      <= DATA;
                    end
                    else begin
                        baud_count <= baud_count + 1'b1;
                    end
                end

                DATA: begin
                    if (baud_tick) begin
                        baud_count <= 0;

                        if (bit_count == 3'd7) begin
                            tx    <= 1'b1;
                            state <= STOP;
                        end
                        else begin
                            shift_reg <= {1'b0, shift_reg[7:1]};
                            tx        <= shift_reg[1];
                            bit_count <= bit_count + 1'b1;
                        end
                    end
                    else begin
                        baud_count <= baud_count + 1'b1;
                    end
                end

                STOP: begin
                    if (baud_tick) begin
                        baud_count <= 0;
                        state      <= IDLE;
                        done       <= 1'b1;
                    end
                    else begin
                        baud_count <= baud_count + 1'b1;
                    end
                end

                default: begin
                    state <= IDLE;
                    tx    <= 1'b1;
                end

            endcase
        end
    end

endmodule

`default_nettype wire
