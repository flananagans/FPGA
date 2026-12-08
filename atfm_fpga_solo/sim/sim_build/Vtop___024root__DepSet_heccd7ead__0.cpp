// Verilated -*- C++ -*-
// DESCRIPTION: Verilator output: Design implementation internals
// See Vtop.h for the primary calling header

#include "Vtop__pch.h"
#include "Vtop___024root.h"

VL_INLINE_OPT void Vtop___024root___ico_sequent__TOP__0(Vtop___024root* vlSelf) {
    if (false && vlSelf) {}  // Prevent unused
    Vtop__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vtop___024root___ico_sequent__TOP__0\n"); );
    // Body
    vlSelf->pid_controller__DOT__clk = vlSelf->clk;
    vlSelf->pid_controller__DOT__rst = vlSelf->rst;
    vlSelf->pid_controller__DOT__data_valid_in = vlSelf->data_valid_in;
    vlSelf->pid_controller__DOT__inp_state = vlSelf->inp_state;
    vlSelf->pid_controller__DOT__des_state = vlSelf->des_state;
    vlSelf->pid_controller__DOT__Kp = vlSelf->Kp;
    vlSelf->pid_controller__DOT__Ki = vlSelf->Ki;
    vlSelf->pid_controller__DOT__Kd = vlSelf->Kd;
    vlSelf->busy = vlSelf->pid_controller__DOT__busy;
    vlSelf->out_cmd = vlSelf->pid_controller__DOT__out_cmd;
    vlSelf->sat_hi = vlSelf->pid_controller__DOT__sat_hi;
    vlSelf->sat_lo = vlSelf->pid_controller__DOT__sat_lo;
    vlSelf->data_valid_out = vlSelf->pid_controller__DOT__data_valid_out;
    vlSelf->pid_controller__DOT__non_pos_i_prod = (1U 
                                                   & (vlSelf->pid_controller__DOT__i_prod 
                                                      >> 0x1cU));
    vlSelf->pid_controller__DOT__p_term = (0x1fffffffU 
                                           & VL_SHIFTRS_III(29,29,32, vlSelf->pid_controller__DOT__p_prod, 7U));
    vlSelf->pid_controller__DOT__accept_data = ((~ (IData)(vlSelf->pid_controller__DOT__busy)) 
                                                & (IData)(vlSelf->data_valid_in));
    vlSelf->pid_controller__DOT__vel = (0x1fffU & (
                                                   VL_EXTENDS_II(13,12, (IData)(vlSelf->des_state)) 
                                                   - 
                                                   VL_EXTENDS_II(13,12, (IData)(vlSelf->inp_state))));
    vlSelf->pid_controller__DOT__i_next = (0x3fffffffU 
                                           & (VL_EXTENDS_II(30,29, vlSelf->pid_controller__DOT__i_current) 
                                              + VL_EXTENDS_II(30,29, vlSelf->pid_controller__DOT__i_prod)));
    vlSelf->pid_controller__DOT__d_prod = (0x1fffffffU 
                                           & (IData)(
                                                     (0x3ffffffffULL 
                                                      & VL_SHIFTRS_QQI(34,34,32, vlSelf->pid_controller__DOT__d_wide_prod, 5U))));
    vlSelf->pid_controller__DOT__deriv_vel = (0x7ffffU 
                                              & (VL_EXTENDS_II(19,13, (IData)(vlSelf->pid_controller__DOT__vel)) 
                                                 - 
                                                 VL_EXTENDS_II(19,13, (IData)(vlSelf->pid_controller__DOT__vel_d))));
    vlSelf->pid_controller__DOT__d_term = (0x1fffffffU 
                                           & VL_SHIFTRS_III(29,29,32, vlSelf->pid_controller__DOT__d_prod, 7U));
    vlSelf->pid_controller__DOT__unbounded_pid_sum 
        = VL_SHIFTRS_III(32,32,32, (VL_EXTENDS_II(32,29, vlSelf->pid_controller__DOT__p_prod) 
                                    + (VL_EXTENDS_II(32,29, vlSelf->pid_controller__DOT__i_current) 
                                       + VL_EXTENDS_II(32,29, vlSelf->pid_controller__DOT__d_prod))), 7U);
    vlSelf->pid_controller__DOT__deriv_scaled = (0xfffffU 
                                                 & VL_SHIFTL_III(20,20,32, 
                                                                 VL_EXTENDS_II(20,19, vlSelf->pid_controller__DOT__deriv_vel), 5U));
    vlSelf->pid_controller__DOT__i_clamp = ((VL_LTS_III(32, 0x7ffU, vlSelf->pid_controller__DOT__unbounded_pid_sum) 
                                             & VL_LTS_III(32, 0U, 
                                                          VL_EXTENDS_II(32,29, vlSelf->pid_controller__DOT__i_prod))) 
                                            | (VL_GTS_III(32, 0xfffff800U, vlSelf->pid_controller__DOT__unbounded_pid_sum) 
                                               & VL_GTS_III(32, 0U, 
                                                            VL_EXTENDS_II(32,29, vlSelf->pid_controller__DOT__i_prod))));
    vlSelf->pid_controller__DOT__deriv_vel_filt = (0xfffffU 
                                                   & (vlSelf->pid_controller__DOT__deriv_vel_filt_d 
                                                      + 
                                                      VL_SHIFTRS_III(20,20,32, 
                                                                     (0xfffffU 
                                                                      & (vlSelf->pid_controller__DOT__deriv_scaled 
                                                                         - vlSelf->pid_controller__DOT__deriv_vel_filt_d)), 3U)));
    vlSelf->pid_controller__DOT__i_bounded = (0x1fffffffU 
                                              & ((IData)(vlSelf->pid_controller__DOT__i_clamp)
                                                  ? vlSelf->pid_controller__DOT__i_current
                                                  : 
                                                 (VL_LTS_III(30, 0x6659U, vlSelf->pid_controller__DOT__i_next)
                                                   ? 0x6659U
                                                   : 
                                                  (VL_GTS_III(30, 0x3fff99a7U, vlSelf->pid_controller__DOT__i_next)
                                                    ? 0x1fff99a7U
                                                    : vlSelf->pid_controller__DOT__i_next))));
    vlSelf->pid_controller__DOT__pid_sum = VL_SHIFTRS_III(32,32,32, 
                                                          (VL_EXTENDS_II(32,29, vlSelf->pid_controller__DOT__p_prod) 
                                                           + 
                                                           (VL_EXTENDS_II(32,29, vlSelf->pid_controller__DOT__i_bounded) 
                                                            + 
                                                            VL_EXTENDS_II(32,29, vlSelf->pid_controller__DOT__d_prod))), 7U);
    vlSelf->pid_controller__DOT__sat_hi_current = VL_LTS_III(32, 0x7ffU, vlSelf->pid_controller__DOT__pid_sum);
    vlSelf->pid_controller__DOT__sat_lo_current = VL_GTS_III(32, 0xfffff800U, vlSelf->pid_controller__DOT__pid_sum);
}

void Vtop___024root___eval_ico(Vtop___024root* vlSelf) {
    if (false && vlSelf) {}  // Prevent unused
    Vtop__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vtop___024root___eval_ico\n"); );
    // Body
    if ((1ULL & vlSelf->__VicoTriggered.word(0U))) {
        Vtop___024root___ico_sequent__TOP__0(vlSelf);
    }
}

void Vtop___024root___eval_triggers__ico(Vtop___024root* vlSelf);

bool Vtop___024root___eval_phase__ico(Vtop___024root* vlSelf) {
    if (false && vlSelf) {}  // Prevent unused
    Vtop__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vtop___024root___eval_phase__ico\n"); );
    // Init
    CData/*0:0*/ __VicoExecute;
    // Body
    Vtop___024root___eval_triggers__ico(vlSelf);
    __VicoExecute = vlSelf->__VicoTriggered.any();
    if (__VicoExecute) {
        Vtop___024root___eval_ico(vlSelf);
    }
    return (__VicoExecute);
}

void Vtop___024root___eval_act(Vtop___024root* vlSelf) {
    if (false && vlSelf) {}  // Prevent unused
    Vtop__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vtop___024root___eval_act\n"); );
}

VL_INLINE_OPT void Vtop___024root___nba_sequent__TOP__0(Vtop___024root* vlSelf) {
    if (false && vlSelf) {}  // Prevent unused
    Vtop__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vtop___024root___nba_sequent__TOP__0\n"); );
    // Body
    vlSelf->pid_controller__DOT__busy = ((1U & (~ (IData)(vlSelf->rst))) 
                                         && (IData)(vlSelf->pid_controller__DOT__accept_data));
    if (vlSelf->rst) {
        vlSelf->pid_controller__DOT__deriv_vel_filt_d = 0U;
        vlSelf->pid_controller__DOT__vel_d = 0U;
        vlSelf->pid_controller__DOT__sat_lo = 0U;
        vlSelf->pid_controller__DOT__sat_hi = 0U;
        vlSelf->pid_controller__DOT__out_cmd = 0U;
        vlSelf->pid_controller__DOT__d_wide_prod = 0ULL;
        vlSelf->pid_controller__DOT__p_prod = 0U;
        vlSelf->pid_controller__DOT__i_prod = 0U;
        vlSelf->pid_controller__DOT__i_current = 0U;
    } else {
        if (vlSelf->pid_controller__DOT__accept_data) {
            vlSelf->pid_controller__DOT__deriv_vel_filt_d 
                = vlSelf->pid_controller__DOT__deriv_vel_filt;
            vlSelf->pid_controller__DOT__vel_d = vlSelf->pid_controller__DOT__vel;
            vlSelf->pid_controller__DOT__d_wide_prod 
                = (0x3ffffffffULL & VL_MULS_QQQ(34, 
                                                (0x3ffffffffULL 
                                                 & VL_EXTENDS_QI(34,20, vlSelf->pid_controller__DOT__deriv_vel_filt)), 
                                                (0x3ffffffffULL 
                                                 & VL_EXTENDS_QI(34,16, (IData)(vlSelf->Kd)))));
            vlSelf->pid_controller__DOT__p_prod = (0x1fffffffU 
                                                   & VL_MULS_III(29, 
                                                                 (0x1fffffffU 
                                                                  & VL_EXTENDS_II(29,13, (IData)(vlSelf->pid_controller__DOT__vel))), 
                                                                 (0x1fffffffU 
                                                                  & VL_EXTENDS_II(29,16, (IData)(vlSelf->Kp)))));
            vlSelf->pid_controller__DOT__i_prod = (0x1fffffffU 
                                                   & VL_MULS_III(29, 
                                                                 (0x1fffffffU 
                                                                  & VL_EXTENDS_II(29,13, (IData)(vlSelf->pid_controller__DOT__vel))), 
                                                                 (0x1fffffffU 
                                                                  & VL_EXTENDS_II(29,16, (IData)(vlSelf->Ki)))));
        }
        if (vlSelf->pid_controller__DOT__update_out) {
            vlSelf->pid_controller__DOT__sat_lo = (
                                                   VL_GTES_III(32, 0x7ffU, vlSelf->pid_controller__DOT__pid_sum) 
                                                   && VL_GTS_III(32, 0xfffff800U, vlSelf->pid_controller__DOT__pid_sum));
            if (VL_LTS_III(32, 0x7ffU, vlSelf->pid_controller__DOT__pid_sum)) {
                vlSelf->pid_controller__DOT__sat_hi = 1U;
                vlSelf->pid_controller__DOT__out_cmd = 0x7ffU;
            } else {
                vlSelf->pid_controller__DOT__sat_hi = 0U;
                vlSelf->pid_controller__DOT__out_cmd 
                    = (VL_GTS_III(32, 0xfffff800U, vlSelf->pid_controller__DOT__pid_sum)
                        ? 0x800U : (0xfffU & vlSelf->pid_controller__DOT__pid_sum));
            }
            vlSelf->pid_controller__DOT__i_current 
                = vlSelf->pid_controller__DOT__i_bounded;
        }
    }
    vlSelf->pid_controller__DOT__data_valid_out = (
                                                   (1U 
                                                    & (~ (IData)(vlSelf->rst))) 
                                                   && (IData)(vlSelf->pid_controller__DOT__update_out));
    vlSelf->busy = vlSelf->pid_controller__DOT__busy;
    vlSelf->data_valid_out = vlSelf->pid_controller__DOT__data_valid_out;
    vlSelf->sat_lo = vlSelf->pid_controller__DOT__sat_lo;
    vlSelf->sat_hi = vlSelf->pid_controller__DOT__sat_hi;
    vlSelf->out_cmd = vlSelf->pid_controller__DOT__out_cmd;
    vlSelf->pid_controller__DOT__d_prod = (0x1fffffffU 
                                           & (IData)(
                                                     (0x3ffffffffULL 
                                                      & VL_SHIFTRS_QQI(34,34,32, vlSelf->pid_controller__DOT__d_wide_prod, 5U))));
    vlSelf->pid_controller__DOT__p_term = (0x1fffffffU 
                                           & VL_SHIFTRS_III(29,29,32, vlSelf->pid_controller__DOT__p_prod, 7U));
    vlSelf->pid_controller__DOT__non_pos_i_prod = (1U 
                                                   & (vlSelf->pid_controller__DOT__i_prod 
                                                      >> 0x1cU));
    vlSelf->pid_controller__DOT__update_out = ((~ (IData)(vlSelf->rst)) 
                                               & (IData)(vlSelf->pid_controller__DOT__accept_data));
    vlSelf->pid_controller__DOT__i_next = (0x3fffffffU 
                                           & (VL_EXTENDS_II(30,29, vlSelf->pid_controller__DOT__i_current) 
                                              + VL_EXTENDS_II(30,29, vlSelf->pid_controller__DOT__i_prod)));
    vlSelf->pid_controller__DOT__d_term = (0x1fffffffU 
                                           & VL_SHIFTRS_III(29,29,32, vlSelf->pid_controller__DOT__d_prod, 7U));
    vlSelf->pid_controller__DOT__unbounded_pid_sum 
        = VL_SHIFTRS_III(32,32,32, (VL_EXTENDS_II(32,29, vlSelf->pid_controller__DOT__p_prod) 
                                    + (VL_EXTENDS_II(32,29, vlSelf->pid_controller__DOT__i_current) 
                                       + VL_EXTENDS_II(32,29, vlSelf->pid_controller__DOT__d_prod))), 7U);
    vlSelf->pid_controller__DOT__accept_data = ((~ (IData)(vlSelf->pid_controller__DOT__busy)) 
                                                & (IData)(vlSelf->data_valid_in));
    vlSelf->pid_controller__DOT__i_clamp = ((VL_LTS_III(32, 0x7ffU, vlSelf->pid_controller__DOT__unbounded_pid_sum) 
                                             & VL_LTS_III(32, 0U, 
                                                          VL_EXTENDS_II(32,29, vlSelf->pid_controller__DOT__i_prod))) 
                                            | (VL_GTS_III(32, 0xfffff800U, vlSelf->pid_controller__DOT__unbounded_pid_sum) 
                                               & VL_GTS_III(32, 0U, 
                                                            VL_EXTENDS_II(32,29, vlSelf->pid_controller__DOT__i_prod))));
    vlSelf->pid_controller__DOT__i_bounded = (0x1fffffffU 
                                              & ((IData)(vlSelf->pid_controller__DOT__i_clamp)
                                                  ? vlSelf->pid_controller__DOT__i_current
                                                  : 
                                                 (VL_LTS_III(30, 0x6659U, vlSelf->pid_controller__DOT__i_next)
                                                   ? 0x6659U
                                                   : 
                                                  (VL_GTS_III(30, 0x3fff99a7U, vlSelf->pid_controller__DOT__i_next)
                                                    ? 0x1fff99a7U
                                                    : vlSelf->pid_controller__DOT__i_next))));
    vlSelf->pid_controller__DOT__pid_sum = VL_SHIFTRS_III(32,32,32, 
                                                          (VL_EXTENDS_II(32,29, vlSelf->pid_controller__DOT__p_prod) 
                                                           + 
                                                           (VL_EXTENDS_II(32,29, vlSelf->pid_controller__DOT__i_bounded) 
                                                            + 
                                                            VL_EXTENDS_II(32,29, vlSelf->pid_controller__DOT__d_prod))), 7U);
    vlSelf->pid_controller__DOT__sat_hi_current = VL_LTS_III(32, 0x7ffU, vlSelf->pid_controller__DOT__pid_sum);
    vlSelf->pid_controller__DOT__sat_lo_current = VL_GTS_III(32, 0xfffff800U, vlSelf->pid_controller__DOT__pid_sum);
}

VL_INLINE_OPT void Vtop___024root___nba_sequent__TOP__1(Vtop___024root* vlSelf) {
    if (false && vlSelf) {}  // Prevent unused
    Vtop__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vtop___024root___nba_sequent__TOP__1\n"); );
    // Body
    vlSelf->pid_controller__DOT__deriv_vel = (0x7ffffU 
                                              & (VL_EXTENDS_II(19,13, (IData)(vlSelf->pid_controller__DOT__vel)) 
                                                 - 
                                                 VL_EXTENDS_II(19,13, (IData)(vlSelf->pid_controller__DOT__vel_d))));
    vlSelf->pid_controller__DOT__deriv_scaled = (0xfffffU 
                                                 & VL_SHIFTL_III(20,20,32, 
                                                                 VL_EXTENDS_II(20,19, vlSelf->pid_controller__DOT__deriv_vel), 5U));
    vlSelf->pid_controller__DOT__deriv_vel_filt = (0xfffffU 
                                                   & (vlSelf->pid_controller__DOT__deriv_vel_filt_d 
                                                      + 
                                                      VL_SHIFTRS_III(20,20,32, 
                                                                     (0xfffffU 
                                                                      & (vlSelf->pid_controller__DOT__deriv_scaled 
                                                                         - vlSelf->pid_controller__DOT__deriv_vel_filt_d)), 3U)));
}

void Vtop___024root___eval_nba(Vtop___024root* vlSelf) {
    if (false && vlSelf) {}  // Prevent unused
    Vtop__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vtop___024root___eval_nba\n"); );
    // Body
    if ((1ULL & vlSelf->__VnbaTriggered.word(0U))) {
        Vtop___024root___nba_sequent__TOP__0(vlSelf);
        Vtop___024root___nba_sequent__TOP__1(vlSelf);
    }
}

void Vtop___024root___eval_triggers__act(Vtop___024root* vlSelf);

bool Vtop___024root___eval_phase__act(Vtop___024root* vlSelf) {
    if (false && vlSelf) {}  // Prevent unused
    Vtop__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vtop___024root___eval_phase__act\n"); );
    // Init
    VlTriggerVec<1> __VpreTriggered;
    CData/*0:0*/ __VactExecute;
    // Body
    Vtop___024root___eval_triggers__act(vlSelf);
    __VactExecute = vlSelf->__VactTriggered.any();
    if (__VactExecute) {
        __VpreTriggered.andNot(vlSelf->__VactTriggered, vlSelf->__VnbaTriggered);
        vlSelf->__VnbaTriggered.thisOr(vlSelf->__VactTriggered);
        Vtop___024root___eval_act(vlSelf);
    }
    return (__VactExecute);
}

bool Vtop___024root___eval_phase__nba(Vtop___024root* vlSelf) {
    if (false && vlSelf) {}  // Prevent unused
    Vtop__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vtop___024root___eval_phase__nba\n"); );
    // Init
    CData/*0:0*/ __VnbaExecute;
    // Body
    __VnbaExecute = vlSelf->__VnbaTriggered.any();
    if (__VnbaExecute) {
        Vtop___024root___eval_nba(vlSelf);
        vlSelf->__VnbaTriggered.clear();
    }
    return (__VnbaExecute);
}

#ifdef VL_DEBUG
VL_ATTR_COLD void Vtop___024root___dump_triggers__ico(Vtop___024root* vlSelf);
#endif  // VL_DEBUG
#ifdef VL_DEBUG
VL_ATTR_COLD void Vtop___024root___dump_triggers__nba(Vtop___024root* vlSelf);
#endif  // VL_DEBUG
#ifdef VL_DEBUG
VL_ATTR_COLD void Vtop___024root___dump_triggers__act(Vtop___024root* vlSelf);
#endif  // VL_DEBUG

void Vtop___024root___eval(Vtop___024root* vlSelf) {
    if (false && vlSelf) {}  // Prevent unused
    Vtop__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vtop___024root___eval\n"); );
    // Init
    IData/*31:0*/ __VicoIterCount;
    CData/*0:0*/ __VicoContinue;
    IData/*31:0*/ __VnbaIterCount;
    CData/*0:0*/ __VnbaContinue;
    // Body
    __VicoIterCount = 0U;
    vlSelf->__VicoFirstIteration = 1U;
    __VicoContinue = 1U;
    while (__VicoContinue) {
        if (VL_UNLIKELY((0x64U < __VicoIterCount))) {
#ifdef VL_DEBUG
            Vtop___024root___dump_triggers__ico(vlSelf);
#endif
            VL_FATAL_MT("/home/biomech/fpga/FPGA/atfm_fpga_solo/hdl/pid_controller.sv", 3, "", "Input combinational region did not converge.");
        }
        __VicoIterCount = ((IData)(1U) + __VicoIterCount);
        __VicoContinue = 0U;
        if (Vtop___024root___eval_phase__ico(vlSelf)) {
            __VicoContinue = 1U;
        }
        vlSelf->__VicoFirstIteration = 0U;
    }
    __VnbaIterCount = 0U;
    __VnbaContinue = 1U;
    while (__VnbaContinue) {
        if (VL_UNLIKELY((0x64U < __VnbaIterCount))) {
#ifdef VL_DEBUG
            Vtop___024root___dump_triggers__nba(vlSelf);
#endif
            VL_FATAL_MT("/home/biomech/fpga/FPGA/atfm_fpga_solo/hdl/pid_controller.sv", 3, "", "NBA region did not converge.");
        }
        __VnbaIterCount = ((IData)(1U) + __VnbaIterCount);
        __VnbaContinue = 0U;
        vlSelf->__VactIterCount = 0U;
        vlSelf->__VactContinue = 1U;
        while (vlSelf->__VactContinue) {
            if (VL_UNLIKELY((0x64U < vlSelf->__VactIterCount))) {
#ifdef VL_DEBUG
                Vtop___024root___dump_triggers__act(vlSelf);
#endif
                VL_FATAL_MT("/home/biomech/fpga/FPGA/atfm_fpga_solo/hdl/pid_controller.sv", 3, "", "Active region did not converge.");
            }
            vlSelf->__VactIterCount = ((IData)(1U) 
                                       + vlSelf->__VactIterCount);
            vlSelf->__VactContinue = 0U;
            if (Vtop___024root___eval_phase__act(vlSelf)) {
                vlSelf->__VactContinue = 1U;
            }
        }
        if (Vtop___024root___eval_phase__nba(vlSelf)) {
            __VnbaContinue = 1U;
        }
    }
}

#ifdef VL_DEBUG
void Vtop___024root___eval_debug_assertions(Vtop___024root* vlSelf) {
    if (false && vlSelf) {}  // Prevent unused
    Vtop__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vtop___024root___eval_debug_assertions\n"); );
    // Body
    if (VL_UNLIKELY((vlSelf->clk & 0xfeU))) {
        Verilated::overWidthError("clk");}
    if (VL_UNLIKELY((vlSelf->rst & 0xfeU))) {
        Verilated::overWidthError("rst");}
    if (VL_UNLIKELY((vlSelf->data_valid_in & 0xfeU))) {
        Verilated::overWidthError("data_valid_in");}
    if (VL_UNLIKELY((vlSelf->inp_state & 0xf000U))) {
        Verilated::overWidthError("inp_state");}
    if (VL_UNLIKELY((vlSelf->des_state & 0xf000U))) {
        Verilated::overWidthError("des_state");}
}
#endif  // VL_DEBUG
