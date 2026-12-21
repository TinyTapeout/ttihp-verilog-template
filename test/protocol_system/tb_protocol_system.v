`timescale 1ns/1ps
`default_nettype none

module tb_protocol_system;

    reg clk;
    reg rst_n;

    reg serial_data;
    reg serial_clk;
    reg load_en;
    reg start;
    reg [7:0] gpio_in;
    reg ref_tx_start;
    reg [7:0] ref_tx_data;

    wire running;
    wire done;
    wire loading;
    wire load_full;

    wire [7:0] gpio_out;
    wire [7:0] gpio_dir;
    wire ref_tx;
    wire ref_busy;
    wire ref_done;

    protocol_system dut (
        .clk(clk),
        .rst_n(rst_n),

        .serial_data(serial_data),
        .serial_clk(serial_clk),
        .load_en(load_en),

        .start(start),

        .gpio_in(gpio_in),
        .gpio_dir(gpio_dir),

        .running(running),
        .done(done),
        .loading(loading),
        .load_full(load_full),

        .gpio_out(gpio_out)
    );

    uart_tx #(.CLKS_PER_BIT(5208)) u_uart_reference (
        .clk(clk),
        .rst_n(rst_n),
        .tx_start(ref_tx_start),
        .tx_data(ref_tx_data),
        .tx(ref_tx),
        .busy(ref_busy),
        .done(ref_done)
    );

    initial begin
        $dumpfile("protocol_system.fst");
        $dumpvars(0, tb_protocol_system);
    end

endmodule

`default_nettype wire
