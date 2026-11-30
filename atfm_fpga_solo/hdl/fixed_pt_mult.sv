// Signed x signed fixed-point multiply.
// Full-range Z needs (WIDTH_X-FRAC_WIDTH_X) + (WIDTH_Y-FRAC_WIDTH_Y) integer bits.
module fixed_pt_mult #(
    parameter int WIDTH_X      = 16, parameter int FRAC_WIDTH_X = 15,
    parameter int WIDTH_Y      = 16, parameter int FRAC_WIDTH_Y = 15,
    parameter int WIDTH_Z      = 32,   // default = full precision for Q1.15 x Q1.15 (Q2.30)
    parameter int FRAC_WIDTH_Z = FRAC_WIDTH_X + FRAC_WIDTH_Y,
    parameter bit CLAMP        = 1     // 1: clamp on overflow, 0: wrap
) (
    input  logic signed [WIDTH_X-1:0] X,
    input  logic signed [WIDTH_Y-1:0] Y,
    output logic signed [WIDTH_Z-1:0] Z,
    output logic                      overflow
);
    localparam int WIDTH_PRODUCT      = WIDTH_X + WIDTH_Y;            // signed x signed -> exact
    localparam int FRAC_WIDTH_PRODUCT = FRAC_WIDTH_X + FRAC_WIDTH_Y;  // fractional bits add

    logic signed [WIDTH_PRODUCT-1:0] product;

    assign product = X * Y;   // both signed -> signed multiply, full precision

    fixed_pt_resize #(
        .WIDTH_X(WIDTH_PRODUCT), .FRAC_WIDTH_X(FRAC_WIDTH_PRODUCT),
        .WIDTH_Z(WIDTH_Z),       .FRAC_WIDTH_Z(FRAC_WIDTH_Z),
        .CLAMP(CLAMP)
    ) product_resize (.X(product), .Z(Z), .overflow(overflow));
endmodule
