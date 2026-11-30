`default_nettype none
module modulator
#(
    MAX_HARMONIC = 10,
    DATA_WIDTH = 18
) (
    input wire          clk,
    input wire          rst,
    input wire          data_valid_in,
    input wire signed [MAX_HARMONIC-1:0][DATA_WIDTH-1:0] a_values,
    input wire signed [MAX_HARMONIC-1:0][DATA_WIDTH-1:0] b_values,
    input wire signed [MAX_HARMONIC-1:0][DATA_WIDTH-1:0] sin_harmonics,
    input wire signed [MAX_HARMONIC-1:0][DATA_WIDTH-1:0] cos_harmonics,
    output logic signed [DATA_WIDTH-1:0] modulator_sum_out, //output should be Q5.13 (range +/-16 since max is ~14)
    output logic data_valid_out,
    output logic busy
);

    // Expected latency (in clk cycles): CORDIC_NUM_ITER + MAX_HARMONIC + 2
    // = (CORDIC_NUM_ITER + 1) + 1 (storing after hgen_valid_out) + MAX_HARMONIC

    localparam MAC_WIDTH = 2*DATA_WIDTH + $clog2(2*MAX_HARMONIC);
    logic signed [MAX_HARMONIC-1:0] [DATA_WIDTH-1:0] a_reg;
    logic signed [MAX_HARMONIC-1:0] [DATA_WIDTH-1:0] b_reg;

    logic signed [MAX_HARMONIC-1:0] [DATA_WIDTH-1:0] sin_reg; // Output sine.
    logic signed [MAX_HARMONIC-1:0] [DATA_WIDTH-1:0] cos_reg; // Output cosine for [1, MAX_HARMONIC]
    // logic mult_acc_active;

    localparam LOAD_MAC_DELAY = 2;
    logic [$clog2(MAX_HARMONIC + LOAD_MAC_DELAY + 1)-1:0] idx;
    logic signed [MAC_WIDTH -1:0] mac_cur, mac_next;

    // clamp values
    // localparam logic signed [MAC_WIDTH-1:0] MOD_SUM_OUT_MAX =  MAC_WIDTH'(2**(DATA_WIDTH-1) - 1);
    // localparam logic signed [MAC_WIDTH-1:0] MOD_SUM_OUT_MIN = -MAC_WIDTH'(2**(DATA_WIDTH-1));

    // logic signed [MAC_WIDTH-1:0] mac_rnd;
    // assign mac_rnd = (mac_cur + (MAC_WIDTH'(1) <<< (DATA_WIDTH-2))) >>> DATA_WIDTH-1;   // round to nearest

    // fxp_resize #(.WI(MAC_WIDTH), .FI(PROD_FRAC), .WO(DATA_WIDTH), .FO(OUT_FRAC))
    // u_out (.x(mac_cur), .y(sum_q));

    localparam int OUT_INT_BITS  = 5;
    localparam int PROD_FRAC = 2*(DATA_WIDTH-1);
    localparam int OUT_FRAC  = DATA_WIDTH-OUT_INT_BITS;
    localparam int MAC_CUR_SHIFT  = PROD_FRAC - OUT_FRAC; // 34 - 13 = 21
    // logic signed [DATA_WIDTH-1:0] raw_mod_sum_out;
    // fixed_pt_resize #(
    //     .WIDTH_X(MAC_WIDTH), .FRAC_WIDTH_X(PROD_FRAC),
    //     .WIDTH_Z(DATA_WIDTH),   .FRAC_WIDTH_Z(OUT_FRAC),
    //     .CLAMP(0)
    // ) mod_sum_resize (.X(mac_cur), .Z(raw_mod_sum_out), .overflow(overflow_err));

    typedef enum logic [1:0] {
        BUFFER,
        MAC,
        DONE
    } state_t;

    state_t mac_state;

    // always_comb begin
    //     mac_next = mac_cur + $signed(a_reg[idx]) * $signed(cos_reg[idx])
    //     + $signed(b_reg[idx]) * $signed(sin_reg[idx]);
    // end


    logic signed [DATA_WIDTH-1:0] a_temp, b_temp, sin_temp, cos_temp;
    logic signed [2*DATA_WIDTH-1:0] prod_a_temp, prod_b_temp;

    always_ff @(posedge clk) begin
        if (rst) begin
            // Outputs
            modulator_sum_out <= 0;
            data_valid_out <= 1'b0;

            // Multiply & Accum
            mac_cur <= '0;
            idx <= 0;
            mac_state <= BUFFER;

            busy <= 1'b0;
            a_reg <= '0;
            b_reg <= '0;
            sin_reg <= '0;
            cos_reg <= '0;

        end else begin
            data_valid_out <= 1'b0;

            // LOAD Stage 1: takes one cycle after BUFFER
            a_temp   <= (idx < MAX_HARMONIC) ? a_reg[idx]   : '0;
            b_temp   <= (idx < MAX_HARMONIC) ? b_reg[idx]   : '0;
            sin_temp <= (idx < MAX_HARMONIC) ? sin_reg[idx] : '0;
            cos_temp <= (idx < MAX_HARMONIC) ? cos_reg[idx] : '0;
            // Stage 2: takes one cycle after LOAD
            prod_a_temp <= a_temp * sin_temp;
            prod_b_temp <= b_temp * cos_temp;

            case (mac_state)
                BUFFER: begin
                    if (data_valid_in && !busy) begin //accepting a, b values
                        a_reg <= a_values;
                        b_reg <= b_values;

                        sin_reg <= sin_harmonics;
                        cos_reg <= cos_harmonics;

                        busy <= 1'b1;
                        mac_state <= MAC;

                        //reset
                        idx <= '0;
                        mac_cur <= '0;
                    end
                end

                MAC: begin
                    idx <= idx + 1;
                    //need to wait for Stage 1 and 2 to finish first
                    if (idx >= LOAD_MAC_DELAY) mac_cur <= mac_cur + prod_a_temp + prod_b_temp; // first mac_cur is garbage (not calculated yet)
                    // else if (idx == MAX_HARMONIC - 1) mac_pipe_count <= mac_pipe_count + 1;
                    // else if (mac_pipe_count == LOAD_MAC_DELAY) mac_state <= DONE;
                    if (idx == MAX_HARMONIC + LOAD_MAC_DELAY - 1) mac_state <= DONE; //idx = 11
                end

                DONE: begin
                    modulator_sum_out <= mac_cur >>> MAC_CUR_SHIFT;
                    // modulator_sum_out <= mac_cur >>> (DATA_WIDTH - 1);
                    // modulator_sum_out <= (mac_rnd > OUT_MAX) ? MOD_SUM_OUT_MAX[DATA_WIDTH-1:0] :
                    //                      (mac_rnd < OUT_MIN) ? MOD_SUM_OUT_MIN[DATA_WIDTH-1:0] :
                    //                       mac_rnd[DATA_WIDTH-1:0];
                    data_valid_out    <= 1'b1;
                    busy              <= 1'b0;
                    mac_state         <= BUFFER;
                end

                default: mac_state <= BUFFER;

            endcase
        end

    end

endmodule
`default_nettype wire
