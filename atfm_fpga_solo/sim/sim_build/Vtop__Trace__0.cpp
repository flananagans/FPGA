// Verilated -*- C++ -*-
// DESCRIPTION: Verilator output: Tracing implementation internals
#include "verilated_vcd_c.h"
#include "Vtop__Syms.h"


void Vtop___024root__trace_chg_0_sub_0(Vtop___024root* vlSelf, VerilatedVcd::Buffer* bufp);

void Vtop___024root__trace_chg_0(void* voidSelf, VerilatedVcd::Buffer* bufp) {
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vtop___024root__trace_chg_0\n"); );
    // Init
    Vtop___024root* const __restrict vlSelf VL_ATTR_UNUSED = static_cast<Vtop___024root*>(voidSelf);
    Vtop__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    if (VL_UNLIKELY(!vlSymsp->__Vm_activity)) return;
    // Body
    Vtop___024root__trace_chg_0_sub_0((&vlSymsp->TOP), bufp);
}

void Vtop___024root__trace_chg_0_sub_0(Vtop___024root* vlSelf, VerilatedVcd::Buffer* bufp) {
    if (false && vlSelf) {}  // Prevent unused
    Vtop__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vtop___024root__trace_chg_0_sub_0\n"); );
    // Init
    uint32_t* const oldp VL_ATTR_UNUSED = bufp->oldp(vlSymsp->__Vm_baseCode + 1);
    // Body
    bufp->chgBit(oldp+0,(vlSelf->clk));
    bufp->chgBit(oldp+1,(vlSelf->rst));
    bufp->chgBit(oldp+2,(vlSelf->data_valid_in));
    bufp->chgSData(oldp+3,(vlSelf->inp_state),12);
    bufp->chgSData(oldp+4,(vlSelf->des_state),12);
    bufp->chgSData(oldp+5,(vlSelf->Kp),16);
    bufp->chgSData(oldp+6,(vlSelf->Ki),16);
    bufp->chgSData(oldp+7,(vlSelf->Kd),16);
    bufp->chgSData(oldp+8,(vlSelf->out_cmd),12);
    bufp->chgBit(oldp+9,(vlSelf->sat_hi));
    bufp->chgBit(oldp+10,(vlSelf->sat_lo));
    bufp->chgBit(oldp+11,(vlSelf->data_valid_out));
    bufp->chgBit(oldp+12,(vlSelf->busy));
    bufp->chgBit(oldp+13,(vlSelf->pid_controller__DOT__clk));
    bufp->chgBit(oldp+14,(vlSelf->pid_controller__DOT__rst));
    bufp->chgBit(oldp+15,(vlSelf->pid_controller__DOT__data_valid_in));
    bufp->chgSData(oldp+16,(vlSelf->pid_controller__DOT__inp_state),12);
    bufp->chgSData(oldp+17,(vlSelf->pid_controller__DOT__des_state),12);
    bufp->chgSData(oldp+18,(vlSelf->pid_controller__DOT__Kp),16);
    bufp->chgSData(oldp+19,(vlSelf->pid_controller__DOT__Ki),16);
    bufp->chgSData(oldp+20,(vlSelf->pid_controller__DOT__Kd),16);
    bufp->chgSData(oldp+21,(vlSelf->pid_controller__DOT__out_cmd),12);
    bufp->chgBit(oldp+22,(vlSelf->pid_controller__DOT__sat_hi));
    bufp->chgBit(oldp+23,(vlSelf->pid_controller__DOT__sat_lo));
    bufp->chgBit(oldp+24,(vlSelf->pid_controller__DOT__data_valid_out));
    bufp->chgBit(oldp+25,(vlSelf->pid_controller__DOT__busy));
    bufp->chgBit(oldp+26,(vlSelf->pid_controller__DOT__accept_data));
    bufp->chgBit(oldp+27,(vlSelf->pid_controller__DOT__update_out));
    bufp->chgSData(oldp+28,(vlSelf->pid_controller__DOT__vel),13);
    bufp->chgSData(oldp+29,(vlSelf->pid_controller__DOT__vel_d),13);
    bufp->chgIData(oldp+30,(vlSelf->pid_controller__DOT__deriv_vel),19);
    bufp->chgIData(oldp+31,(vlSelf->pid_controller__DOT__deriv_scaled),20);
    bufp->chgIData(oldp+32,(vlSelf->pid_controller__DOT__deriv_vel_filt),20);
    bufp->chgIData(oldp+33,(vlSelf->pid_controller__DOT__deriv_vel_filt_d),20);
    bufp->chgIData(oldp+34,(vlSelf->pid_controller__DOT__p_prod),29);
    bufp->chgIData(oldp+35,(vlSelf->pid_controller__DOT__i_prod),29);
    bufp->chgIData(oldp+36,(vlSelf->pid_controller__DOT__d_prod),29);
    bufp->chgQData(oldp+37,(vlSelf->pid_controller__DOT__d_wide_prod),34);
    bufp->chgIData(oldp+39,(vlSelf->pid_controller__DOT__p_term),29);
    bufp->chgIData(oldp+40,(vlSelf->pid_controller__DOT__d_term),29);
    bufp->chgIData(oldp+41,(vlSelf->pid_controller__DOT__i_next),30);
    bufp->chgIData(oldp+42,(vlSelf->pid_controller__DOT__i_current),29);
    bufp->chgIData(oldp+43,(vlSelf->pid_controller__DOT__pid_sum),32);
    bufp->chgIData(oldp+44,(vlSelf->pid_controller__DOT__unbounded_pid_sum),32);
    bufp->chgBit(oldp+45,(vlSelf->pid_controller__DOT__non_pos_i_prod));
    bufp->chgBit(oldp+46,(vlSelf->pid_controller__DOT__i_clamp));
    bufp->chgBit(oldp+47,(vlSelf->pid_controller__DOT__sat_hi_current));
    bufp->chgBit(oldp+48,(vlSelf->pid_controller__DOT__sat_lo_current));
    bufp->chgIData(oldp+49,(vlSelf->pid_controller__DOT__i_bounded),29);
}

void Vtop___024root__trace_cleanup(void* voidSelf, VerilatedVcd* /*unused*/) {
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vtop___024root__trace_cleanup\n"); );
    // Init
    Vtop___024root* const __restrict vlSelf VL_ATTR_UNUSED = static_cast<Vtop___024root*>(voidSelf);
    Vtop__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    VlUnpacked<CData/*0:0*/, 1> __Vm_traceActivity;
    for (int __Vi0 = 0; __Vi0 < 1; ++__Vi0) {
        __Vm_traceActivity[__Vi0] = 0;
    }
    // Body
    vlSymsp->__Vm_activity = false;
    __Vm_traceActivity[0U] = 0U;
}
