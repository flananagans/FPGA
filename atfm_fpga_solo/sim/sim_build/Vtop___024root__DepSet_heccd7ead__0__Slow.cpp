// Verilated -*- C++ -*-
// DESCRIPTION: Verilator output: Design implementation internals
// See Vtop.h for the primary calling header

#include "Vtop__pch.h"
#include "Vtop___024root.h"

VL_ATTR_COLD void Vtop___024root___eval_static(Vtop___024root* vlSelf) {
    if (false && vlSelf) {}  // Prevent unused
    Vtop__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vtop___024root___eval_static\n"); );
}

VL_ATTR_COLD void Vtop___024root___eval_initial(Vtop___024root* vlSelf) {
    if (false && vlSelf) {}  // Prevent unused
    Vtop__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vtop___024root___eval_initial\n"); );
    // Body
    vlSelf->__Vtrigprevexpr___TOP__clk__0 = vlSelf->clk;
}

VL_ATTR_COLD void Vtop___024root___eval_final(Vtop___024root* vlSelf) {
    if (false && vlSelf) {}  // Prevent unused
    Vtop__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vtop___024root___eval_final\n"); );
}

#ifdef VL_DEBUG
VL_ATTR_COLD void Vtop___024root___dump_triggers__stl(Vtop___024root* vlSelf);
#endif  // VL_DEBUG
VL_ATTR_COLD bool Vtop___024root___eval_phase__stl(Vtop___024root* vlSelf);

VL_ATTR_COLD void Vtop___024root___eval_settle(Vtop___024root* vlSelf) {
    if (false && vlSelf) {}  // Prevent unused
    Vtop__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vtop___024root___eval_settle\n"); );
    // Init
    IData/*31:0*/ __VstlIterCount;
    CData/*0:0*/ __VstlContinue;
    // Body
    __VstlIterCount = 0U;
    vlSelf->__VstlFirstIteration = 1U;
    __VstlContinue = 1U;
    while (__VstlContinue) {
        if (VL_UNLIKELY((0x64U < __VstlIterCount))) {
#ifdef VL_DEBUG
            Vtop___024root___dump_triggers__stl(vlSelf);
#endif
            VL_FATAL_MT("/home/biomech/fpga/FPGA/atfm_fpga_solo/hdl/pid_controller.sv", 3, "", "Settle region did not converge.");
        }
        __VstlIterCount = ((IData)(1U) + __VstlIterCount);
        __VstlContinue = 0U;
        if (Vtop___024root___eval_phase__stl(vlSelf)) {
            __VstlContinue = 1U;
        }
        vlSelf->__VstlFirstIteration = 0U;
    }
}

#ifdef VL_DEBUG
VL_ATTR_COLD void Vtop___024root___dump_triggers__stl(Vtop___024root* vlSelf) {
    if (false && vlSelf) {}  // Prevent unused
    Vtop__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vtop___024root___dump_triggers__stl\n"); );
    // Body
    if ((1U & (~ (IData)(vlSelf->__VstlTriggered.any())))) {
        VL_DBG_MSGF("         No triggers active\n");
    }
    if ((1ULL & vlSelf->__VstlTriggered.word(0U))) {
        VL_DBG_MSGF("         'stl' region trigger index 0 is active: Internal 'stl' trigger - first iteration\n");
    }
}
#endif  // VL_DEBUG

void Vtop___024root___ico_sequent__TOP__0(Vtop___024root* vlSelf);

VL_ATTR_COLD void Vtop___024root___eval_stl(Vtop___024root* vlSelf) {
    if (false && vlSelf) {}  // Prevent unused
    Vtop__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vtop___024root___eval_stl\n"); );
    // Body
    if ((1ULL & vlSelf->__VstlTriggered.word(0U))) {
        Vtop___024root___ico_sequent__TOP__0(vlSelf);
    }
}

VL_ATTR_COLD void Vtop___024root___eval_triggers__stl(Vtop___024root* vlSelf);

VL_ATTR_COLD bool Vtop___024root___eval_phase__stl(Vtop___024root* vlSelf) {
    if (false && vlSelf) {}  // Prevent unused
    Vtop__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vtop___024root___eval_phase__stl\n"); );
    // Init
    CData/*0:0*/ __VstlExecute;
    // Body
    Vtop___024root___eval_triggers__stl(vlSelf);
    __VstlExecute = vlSelf->__VstlTriggered.any();
    if (__VstlExecute) {
        Vtop___024root___eval_stl(vlSelf);
    }
    return (__VstlExecute);
}

#ifdef VL_DEBUG
VL_ATTR_COLD void Vtop___024root___dump_triggers__ico(Vtop___024root* vlSelf) {
    if (false && vlSelf) {}  // Prevent unused
    Vtop__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vtop___024root___dump_triggers__ico\n"); );
    // Body
    if ((1U & (~ (IData)(vlSelf->__VicoTriggered.any())))) {
        VL_DBG_MSGF("         No triggers active\n");
    }
    if ((1ULL & vlSelf->__VicoTriggered.word(0U))) {
        VL_DBG_MSGF("         'ico' region trigger index 0 is active: Internal 'ico' trigger - first iteration\n");
    }
}
#endif  // VL_DEBUG

#ifdef VL_DEBUG
VL_ATTR_COLD void Vtop___024root___dump_triggers__act(Vtop___024root* vlSelf) {
    if (false && vlSelf) {}  // Prevent unused
    Vtop__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vtop___024root___dump_triggers__act\n"); );
    // Body
    if ((1U & (~ (IData)(vlSelf->__VactTriggered.any())))) {
        VL_DBG_MSGF("         No triggers active\n");
    }
    if ((1ULL & vlSelf->__VactTriggered.word(0U))) {
        VL_DBG_MSGF("         'act' region trigger index 0 is active: @(posedge clk)\n");
    }
}
#endif  // VL_DEBUG

#ifdef VL_DEBUG
VL_ATTR_COLD void Vtop___024root___dump_triggers__nba(Vtop___024root* vlSelf) {
    if (false && vlSelf) {}  // Prevent unused
    Vtop__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vtop___024root___dump_triggers__nba\n"); );
    // Body
    if ((1U & (~ (IData)(vlSelf->__VnbaTriggered.any())))) {
        VL_DBG_MSGF("         No triggers active\n");
    }
    if ((1ULL & vlSelf->__VnbaTriggered.word(0U))) {
        VL_DBG_MSGF("         'nba' region trigger index 0 is active: @(posedge clk)\n");
    }
}
#endif  // VL_DEBUG

VL_ATTR_COLD void Vtop___024root___ctor_var_reset(Vtop___024root* vlSelf) {
    if (false && vlSelf) {}  // Prevent unused
    Vtop__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vtop___024root___ctor_var_reset\n"); );
    // Body
    vlSelf->clk = VL_RAND_RESET_I(1);
    vlSelf->rst = VL_RAND_RESET_I(1);
    vlSelf->data_valid_in = VL_RAND_RESET_I(1);
    vlSelf->inp_state = VL_RAND_RESET_I(12);
    vlSelf->des_state = VL_RAND_RESET_I(12);
    vlSelf->Kp = VL_RAND_RESET_I(16);
    vlSelf->Ki = VL_RAND_RESET_I(16);
    vlSelf->Kd = VL_RAND_RESET_I(16);
    vlSelf->out_cmd = VL_RAND_RESET_I(12);
    vlSelf->sat_hi = VL_RAND_RESET_I(1);
    vlSelf->sat_lo = VL_RAND_RESET_I(1);
    vlSelf->data_valid_out = VL_RAND_RESET_I(1);
    vlSelf->busy = VL_RAND_RESET_I(1);
    vlSelf->pid_controller__DOT__clk = VL_RAND_RESET_I(1);
    vlSelf->pid_controller__DOT__rst = VL_RAND_RESET_I(1);
    vlSelf->pid_controller__DOT__data_valid_in = VL_RAND_RESET_I(1);
    vlSelf->pid_controller__DOT__inp_state = VL_RAND_RESET_I(12);
    vlSelf->pid_controller__DOT__des_state = VL_RAND_RESET_I(12);
    vlSelf->pid_controller__DOT__Kp = VL_RAND_RESET_I(16);
    vlSelf->pid_controller__DOT__Ki = VL_RAND_RESET_I(16);
    vlSelf->pid_controller__DOT__Kd = VL_RAND_RESET_I(16);
    vlSelf->pid_controller__DOT__out_cmd = VL_RAND_RESET_I(12);
    vlSelf->pid_controller__DOT__sat_hi = VL_RAND_RESET_I(1);
    vlSelf->pid_controller__DOT__sat_lo = VL_RAND_RESET_I(1);
    vlSelf->pid_controller__DOT__data_valid_out = VL_RAND_RESET_I(1);
    vlSelf->pid_controller__DOT__busy = VL_RAND_RESET_I(1);
    vlSelf->pid_controller__DOT__accept_data = VL_RAND_RESET_I(1);
    vlSelf->pid_controller__DOT__update_out = VL_RAND_RESET_I(1);
    vlSelf->pid_controller__DOT__vel = VL_RAND_RESET_I(13);
    vlSelf->pid_controller__DOT__vel_d = VL_RAND_RESET_I(13);
    vlSelf->pid_controller__DOT__deriv_vel = VL_RAND_RESET_I(19);
    vlSelf->pid_controller__DOT__deriv_scaled = VL_RAND_RESET_I(20);
    vlSelf->pid_controller__DOT__deriv_vel_filt = VL_RAND_RESET_I(20);
    vlSelf->pid_controller__DOT__deriv_vel_filt_d = VL_RAND_RESET_I(20);
    vlSelf->pid_controller__DOT__p_prod = VL_RAND_RESET_I(29);
    vlSelf->pid_controller__DOT__i_prod = VL_RAND_RESET_I(29);
    vlSelf->pid_controller__DOT__d_prod = VL_RAND_RESET_I(29);
    vlSelf->pid_controller__DOT__d_wide_prod = VL_RAND_RESET_Q(34);
    vlSelf->pid_controller__DOT__p_term = VL_RAND_RESET_I(29);
    vlSelf->pid_controller__DOT__d_term = VL_RAND_RESET_I(29);
    vlSelf->pid_controller__DOT__i_next = VL_RAND_RESET_I(30);
    vlSelf->pid_controller__DOT__i_current = VL_RAND_RESET_I(29);
    vlSelf->pid_controller__DOT__pid_sum = VL_RAND_RESET_I(32);
    vlSelf->pid_controller__DOT__unbounded_pid_sum = VL_RAND_RESET_I(32);
    vlSelf->pid_controller__DOT__non_pos_i_prod = VL_RAND_RESET_I(1);
    vlSelf->pid_controller__DOT__i_clamp = VL_RAND_RESET_I(1);
    vlSelf->pid_controller__DOT__sat_hi_current = VL_RAND_RESET_I(1);
    vlSelf->pid_controller__DOT__sat_lo_current = VL_RAND_RESET_I(1);
    vlSelf->pid_controller__DOT__i_bounded = VL_RAND_RESET_I(29);
    vlSelf->__Vtrigprevexpr___TOP__clk__0 = VL_RAND_RESET_I(1);
}
