// Verilated -*- C++ -*-
// DESCRIPTION: Verilator output: Design implementation internals
// See Vtop.h for the primary calling header

#include "Vtop__pch.h"

void Vtop___024root___eval_sample(Vtop___024root* vlSelf) {
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vtop___024root___eval_sample\n"); );
    Vtop__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    auto& vlSelfRef = std::ref(*vlSelf).get();
}

#ifdef VL_DEBUG
VL_ATTR_COLD void Vtop___024root___dump_triggers__ico(const VlUnpacked<QData/*63:0*/, 1> &triggers, const std::string &tag);
#endif  // VL_DEBUG
bool Vtop___024root___trigger_anySet__ico(const VlUnpacked<QData/*63:0*/, 1> &in);

bool Vtop___024root___eval_ico(Vtop___024root* vlSelf, CData/*0:0*/ firstIteration) {
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vtop___024root___eval_ico\n"); );
    Vtop__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    auto& vlSelfRef = std::ref(*vlSelf).get();
    // Locals
    CData/*0:0*/ __VicoExecute;
    // Body
    vlSelfRef.__VicoTriggered[0U] = ((0xfffffffffffffffeULL 
                                      & vlSelfRef.__VicoTriggered[0U]) 
                                     | (IData)((IData)(firstIteration)));
#ifdef VL_DEBUG
    if (VL_UNLIKELY(vlSymsp->_vm_contextp__->debug())) {
        Vtop___024root___dump_triggers__ico(vlSelfRef.__VicoTriggered, "ico"s);
    }
#endif
    __VicoExecute = Vtop___024root___trigger_anySet__ico(vlSelfRef.__VicoTriggered);
    if (__VicoExecute) {
        {
            // Inlined CFunc: _eval_body__ico
            if ((1ULL & vlSelfRef.__VicoTriggered[0U])) {
                {
                    // Inlined CFunc: _ico_sequent__TOP__0
                    vlSelfRef.fixed_pt_add__DOT__X 
                        = vlSelfRef.X;
                    vlSelfRef.fixed_pt_add__DOT__Y 
                        = vlSelfRef.Y;
                    vlSelfRef.fixed_pt_add__DOT__x_aligned 
                        = (0x000000ffU & VL_EXTENDS_II(8,7, (IData)(vlSelfRef.fixed_pt_add__DOT__X)));
                    vlSelfRef.fixed_pt_add__DOT__y_aligned 
                        = (0x000000ffU & VL_EXTENDS_II(8,7, (IData)(vlSelfRef.fixed_pt_add__DOT__Y)));
                    vlSelfRef.fixed_pt_add__DOT__sum 
                        = (0x000000ffU & ((IData)(vlSelfRef.fixed_pt_add__DOT__x_aligned) 
                                          - (IData)(vlSelfRef.fixed_pt_add__DOT__y_aligned)));
                    vlSelfRef.fixed_pt_add__DOT__sum_resize__DOT__X 
                        = vlSelfRef.fixed_pt_add__DOT__sum;
                    vlSelfRef.fixed_pt_add__DOT__sum_resize__DOT__t 
                        = (0x000000ffU & VL_SHIFTRS_III(8,8,32, (IData)(vlSelfRef.fixed_pt_add__DOT__sum_resize__DOT__X), 2U));
                    vlSelfRef.fixed_pt_add__DOT__sum_resize__DOT__Z 
                        = (0x0000001fU & (IData)(vlSelfRef.fixed_pt_add__DOT__sum_resize__DOT__t));
                    vlSelfRef.fixed_pt_add__DOT__sum_resize__DOT__g_overflow_check__DOT__top_bits 
                        = (0x0000000fU & ((IData)(vlSelfRef.fixed_pt_add__DOT__sum_resize__DOT__t) 
                                          >> 4U));
                    vlSelfRef.fixed_pt_add__DOT__Z 
                        = vlSelfRef.fixed_pt_add__DOT__sum_resize__DOT__Z;
                    vlSelfRef.fixed_pt_add__DOT__sum_resize__DOT__OVERFLOW 
                        = (1U & (~ ((~ (0U != (IData)(vlSelfRef.fixed_pt_add__DOT__sum_resize__DOT__g_overflow_check__DOT__top_bits))) 
                                    | (0x0000000fU 
                                       == (IData)(vlSelfRef.fixed_pt_add__DOT__sum_resize__DOT__g_overflow_check__DOT__top_bits)))));
                    vlSelfRef.Z = vlSelfRef.fixed_pt_add__DOT__Z;
                    vlSelfRef.fixed_pt_add__DOT__overflow 
                        = vlSelfRef.fixed_pt_add__DOT__sum_resize__DOT__OVERFLOW;
                    vlSelfRef.overflow = vlSelfRef.fixed_pt_add__DOT__overflow;
                }
            }
        }
    }
    return (__VicoExecute);
}

bool Vtop___024root___eval_act(Vtop___024root* vlSelf) {
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vtop___024root___eval_act\n"); );
    Vtop__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    auto& vlSelfRef = std::ref(*vlSelf).get();
    // Body
    return (0U);
}

bool Vtop___024root___eval_inact(Vtop___024root* vlSelf) {
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vtop___024root___eval_inact\n"); );
    Vtop__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    auto& vlSelfRef = std::ref(*vlSelf).get();
    // Body
    return (0U);
}

bool Vtop___024root___eval_nba(Vtop___024root* vlSelf) {
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vtop___024root___eval_nba\n"); );
    Vtop__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    auto& vlSelfRef = std::ref(*vlSelf).get();
    // Body
    return (0U);
}

bool Vtop___024root___eval_obs(Vtop___024root* vlSelf) {
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vtop___024root___eval_obs\n"); );
    Vtop__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    auto& vlSelfRef = std::ref(*vlSelf).get();
    // Body
    return (0U);
}

bool Vtop___024root___eval_react(Vtop___024root* vlSelf) {
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vtop___024root___eval_react\n"); );
    Vtop__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    auto& vlSelfRef = std::ref(*vlSelf).get();
    // Body
    return (0U);
}

void Vtop___024root___eval_postponed(Vtop___024root* vlSelf) {
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vtop___024root___eval_postponed\n"); );
    Vtop__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    auto& vlSelfRef = std::ref(*vlSelf).get();
}

bool Vtop___024root___trigger_anySet__ico(const VlUnpacked<QData/*63:0*/, 1> &in) {
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vtop___024root___trigger_anySet__ico\n"); );
    // Locals
    IData/*31:0*/ n;
    // Body
    n = 0U;
    do {
        if (in[n]) {
            return (1U);
        }
        n = ((IData)(1U) + n);
    } while ((1U > n));
    return (0U);
}

#ifdef VL_DEBUG
void Vtop___024root___eval_debug_assertions(Vtop___024root* vlSelf) {
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vtop___024root___eval_debug_assertions\n"); );
    Vtop__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    auto& vlSelfRef = std::ref(*vlSelf).get();
    // Body
    if (VL_UNLIKELY(((vlSelfRef.X & 0x80U)))) {
        Verilated::overWidthError("X");
    }
    if (VL_UNLIKELY(((vlSelfRef.Y & 0x80U)))) {
        Verilated::overWidthError("Y");
    }
}
#endif  // VL_DEBUG
