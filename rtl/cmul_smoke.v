// Dummy complex multiplier for toolchain check T1.3 (NOT the T6.4 production cmul).
// Signed 8-bit inputs -> signed 18-bit outputs, combinational.
`timescale 1ns/1ps

module cmul_smoke (
    input  wire signed [7:0]  a_re,
    input  wire signed [7:0]  a_im,
    input  wire signed [7:0]  b_re,
    input  wire signed [7:0]  b_im,
    output wire signed [17:0] out_re,
    output wire signed [17:0] out_im
);

    wire signed [15:0] rr = a_re * b_re;
    wire signed [15:0] ii = a_im * b_im;
    wire signed [15:0] ri = a_re * b_im;
    wire signed [15:0] ir = a_im * b_re;

    assign out_re = {{2{rr[15]}}, rr} - {{2{ii[15]}}, ii};
    assign out_im = {{2{ri[15]}}, ri} + {{2{ir[15]}}, ir};

endmodule
