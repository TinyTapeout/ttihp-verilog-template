`default_nettype none

module tt_um_priyanshi_protocol (
    input  wire [7:0] ui_in,
    output wire [7:0] uo_out,
    input  wire [7:0] uio_in,
    output wire [7:0] uio_out,
    output wire [7:0] uio_oe,
    input  wire       ena,
    input  wire       clk,
    input  wire       rst_n
);
    wire running, done, loading, load_full;

    protocol_system u_system (
        .clk(clk), .rst_n(rst_n),
        .serial_data(ui_in[0]), .serial_clk(ui_in[1]),
        .load_en(ui_in[2]), .start(ui_in[3]),
        .gpio_in(uio_in), .gpio_out(uio_out), .gpio_dir(uio_oe),
        .running(running), .done(done),
        .loading(loading), .load_full(load_full)
    );

    assign uo_out = {4'b0, load_full, loading, done, running};

    wire _unused = &{ena, ui_in[7:4], 1'b0};
endmodule

`default_nettype wire
