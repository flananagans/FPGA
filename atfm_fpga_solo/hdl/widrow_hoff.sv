// //// 1. Compute reference vectors and current estimate
//     // for (int j = 0; j < WH_NUM_HARMONICS; j++) {
//     //     float angle = wh_harmonics[j] * pos_rad;

//     //     wh_reference[2*j]     = cosf(angle);
//     //     wh_reference[2*j + 1] = sinf(angle);

//     //     estimated_cogging += (wh_weights[2*j] * wh_reference[2*j]) +
//     //                          (wh_weights[2*j + 1] * wh_reference[2*j + 1]);
//     // }

//     // // 2. Compute residual (Actual effort needed minus what we estimated)
//     // // float residual = raw_pid_effort - estimated_cogging; should be:
//     // float position_error;

//     // // 3. LMS Weight Update (Static Mu + Leakage)
//     // float mu = 0.002f;        // Tuning parameter: Learning rate
//     // float leakage = 0.0001f;  // Tuning parameter: Prevents weight drift

//     // for (int k = 0; k < WH_NUM_HARMONICS * 2; k++) {
//     //     wh_weights[k] = ((1.0f - leakage) * wh_weights[k]) + (mu * position_error * wh_reference[k]);

// `default_nettype none
// module widrow_hoff_coeff_gen #( //coefficient generator
//     parameter MAX_HARMONIC    = 10,
//     parameter DATA_WIDTH      = 16,
//     parameter LEARNING_RATE_PERIOD = 25000 // 100MHz/4kHz = 25000 counts
// ) (
//     input  wire clk,
//     input  wire rst,
//     input  wire data_valid_in, // optional
//     input  wire [DATA_WIDTH-1:0] angle, //
//     input  wire signed [DATA_WIDTH-1:0] mu, //adaptive learning rate
//     input  wire signed [DATA_WIDTH-1:0] leakage, //  should leakge and resid_pos_err be param
//     input  wire signed [DATA_WIDTH-1:0] resid_pos_err,
//     input  wire signed [MAX_HARMONIC-1:0] [DATA_WIDTH-1:0] sin_arr_in,
//     input  wire signed [MAX_HARMONIC-1:0] [DATA_WIDTH-1:0] cos_arr_in,  // [i] = cos((i+1)*angle)
//     output logic signed [MAX_HARMONIC-1:0] [DATA_WIDTH-1:0] an_out,
//     output logic signed [MAX_HARMONIC-1:0] [DATA_WIDTH-1:0] bn_out,
//     output logic data_valid_out // only high once every 1/4kHz
// );
//     logic [$clog2(LEARNING_RATE_PERIOD)-1:0] learn_rate_ctr;
//     logic [$clog2(MAX_HARMONIC)-1:0] harmonic_ctr;

//     typedef enum logic [1:0] {
//         IDLE,
//         UPDATE,
//         DONE
//     } state_t;

//     state_t wid_hoff_state;

//     always_ff @(posedge clk) begin
//         if (rst) begin
//             an_out <= '0;
//             bn_out <= '0;
//             data_valid_out <= 0;
//             learn_rate_ctr <= '0;
//             harmonic_ctr <= '0;
//             wid_hoff_state <= IDLE;
//         end else begin
//             case(wid_hoff_state)
//                 IDLE: begin
//                     data_valid_out <= 1'b0;
//                     if (learn_rate_ctr == LEARNING_RATE_PERIOD - 1) begin
//                         learn_rate_ctr <= '0; //reset
//                         wid_hoff_state <= UPDATE;
//                     end
//                     else learn_rate_ctr <= learn_rate_ctr + 1;
//                 end

//                 UPDATE: begin
//                     learn_rate_ctr <= learn_rate_ctr + 1; //keep counting 4kHz

//                     if (harmonic_ctr <= MAX_HARMONIC - 1) begin
//                         //verify bitwidths of MAC:
//                         an_out[harmonic_ctr] <= an_out[harmonic_ctr] - leakage * an_out[harmonic_ctr] + mu * resid_pos_err * sin_arr_in[harmonic_ctr];
//                         bn_out[harmonic_ctr] <= bn_out[harmonic_ctr] - leakage * bn_out[harmonic_ctr] + mu * resid_pos_err * cos_arr_in[harmonic_ctr];

//                         harmonic_ctr <= harmonic_ctr + 1;
//                     end
//                     else begin // 10th
//                         harmonic_ctr <= '0;
//                         wid_hoff_state <= DONE;
//                     end

//                 end

//                 DONE: begin
//                     learn_rate_ctr <= learn_rate_ctr + 1;
//                     data_valid_out <= 1'b1;
//                     wid_hoff_state <= IDLE;
//                 end
//             endcase

//         end
//     end


// endmodule
// `default_nettype wire
