`timescale 1ns/1ps
`default_nettype none

module tb_protocol_engine;

    reg clk;
    reg rst_n;

    reg prog_we;
    reg [4:0] prog_addr;
    reg [15:0] prog_data;

    reg start;

    wire running;
    wire done;
    wire [7:0] gpio_out;

    protocol_engine dut (
        .clk(clk),
        .rst_n(rst_n),

        .prog_we(prog_we),
        .prog_addr(prog_addr),
        .prog_data(prog_data),

        .start(start),
        .running(running),
        .done(done),

        .gpio_out(gpio_out)
    );

    initial begin
        $dumpfile("protocol_engine.fst");
        $dumpvars(0, tb_protocol_engine);
    end

endmodule

`default_nettype wire
