// Signed x signed fixed-point multiply.
// Full-range Z needs (WIDTH_X-FRAC_WIDTH_X) + (WIDTH_Y-FRAC_WIDTH_Y) integer bits.
`default_nettype none
module fixed_pt_mult #(
    parameter int WIDTH_X      = 16,
    parameter int FRAC_WIDTH_X = 15,
    parameter int WIDTH_Y      = 16,
    parameter int FRAC_WIDTH_Y = 15,
    parameter int WIDTH_Z      = 32,
    parameter int FRAC_WIDTH_Z = FRAC_WIDTH_X + FRAC_WIDTH_Y,
    parameter bit ROUND        = 1,
    parameter bit CLAMP        = 1
) (
    input  wire  signed [WIDTH_X-1:0] X,
    input  wire  signed [WIDTH_Y-1:0] Y,
    output logic signed [WIDTH_Z-1:0] Z,
    output logic                      overflow
);
    localparam int FULL_PROD_WIDTH = WIDTH_X + WIDTH_Y;
    localparam int FRAC_PROD_WIDTH = FRAC_WIDTH_X + FRAC_WIDTH_Y;
    localparam int FRAC_SHIFT      = FRAC_PROD_WIDTH - FRAC_WIDTH_Z;

    localparam signed [WIDTH_Z-1:0] Z_MAX = {1'b0, {(WIDTH_Z-1){1'b1}}};
    localparam signed [WIDTH_Z-1:0] Z_MIN = {1'b1, {(WIDTH_Z-1){1'b0}}};

    logic signed [FULL_PROD_WIDTH-1:0] product;
    logic signed [FULL_PROD_WIDTH:0]   shifted; // +1 bit prevents rounding overflow

    assign product = X * Y;

    always_comb begin
        if (FRAC_SHIFT > 0) begin
            if (ROUND)
                    shifted = ((FULL_PROD_WIDTH+1)'(product) + ((FULL_PROD_WIDTH+1)'(1) <<< (FRAC_SHIFT - 1))) >>> FRAC_SHIFT;
            else    shifted = (FULL_PROD_WIDTH+1)'(product) >>> FRAC_SHIFT;
        end
        else shifted = (FULL_PROD_WIDTH+1)'(product) <<< (-FRAC_SHIFT);

        overflow = (shifted > (FULL_PROD_WIDTH+1)'(Z_MAX)) ||
                   (shifted < (FULL_PROD_WIDTH+1)'(Z_MIN));

        if (CLAMP && overflow) begin
            Z = (shifted > 0) ? Z_MAX : Z_MIN;
        end else begin
            Z = shifted[WIDTH_Z-1:0];
        end
    end
endmodule
`default_nettype wire
