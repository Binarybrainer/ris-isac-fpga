// Integration top: transmit sample -> RIS phase -> echo channel delay -> ISAC correlator.
//   tx (complex) --[cmul x ris_phase]--> RIS-reflected sample
//                --[delay_line, DEPTH=3]--> echo with delay
//                --[isac_corr on real part]--> correlation peak -> delay estimate
// ris_code selects the RIS element phase: 0 -> 0 deg, 1 -> 90 deg, 2 -> 180 deg, 3 -> 270 deg.
`timescale 1ns/1ps
module isac_ris_top (
    input  wire                 clk,
    input  wire                 rst,
    input  wire [1:0]           ris_code,
    input  wire signed [7:0]    tx_re,
    input  wire signed [7:0]    tx_im,
    output wire signed [15:0]   corr_out
);
    wire signed [1:0]  ph_re, ph_im;
    wire signed [7:0]  ph_re8 = ph_re;   // sign-extend 2-bit phasor to 8-bit
    wire signed [7:0]  ph_im8 = ph_im;
    wire signed [16:0] refl_re, refl_im; // reflected sample (cmul output, 3 register stages)
    wire signed [16:0] echo_re, echo_im; // after channel delay
    wire signed [16:0] echo_re_cmp = echo_re;

    ris_phase u_ris (.code(ris_code), .ph_re(ph_re), .ph_im(ph_im));

    cmul u_mul (.clk(clk), .rst(rst), .a_re(tx_re), .a_im(tx_im), .b_re(ph_re8), .b_im(ph_im8),
                .p_re(refl_re), .p_im(refl_im));

    delay_line #(.W(17), .DEPTH(3)) u_ch (.clk(clk), .rst(rst),
                .in_re(refl_re), .in_im(refl_im), .out_re(echo_re), .out_im(echo_im));

    isac_corr #(.W(17), .L(4), .CODE(4'b1011)) u_cor (.clk(clk), .rst(rst),
                .in(echo_re_cmp), .out(corr_out));
endmodule
