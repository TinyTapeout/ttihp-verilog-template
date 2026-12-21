
`timescale 1ns/1ps
`default_nettype none

module tb_uart_tx;

    reg clk;
    reg rst_n;

    reg tx_start;
    reg [7:0] tx_data;

    wire tx;
    wire busy;
    wire done;

    uart_tx #(
        .CLKS_PER_BIT(16)
    ) dut (
        .clk(clk),
        .rst_n(rst_n),
        .tx_start(tx_start),
        .tx_data(tx_data),
        .tx(tx),
        .busy(busy),
        .done(done)
    );

    initial begin
        $dumpfile("uart_tx.fst");
        $dumpvars(0, tb_uart_tx);
    end

endmodule

`default_nettype wire
