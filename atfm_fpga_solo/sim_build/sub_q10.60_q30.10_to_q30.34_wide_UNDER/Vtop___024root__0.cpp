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
void Vtop___024root___ico_sequent__TOP__0(Vtop___024root* vlSelf);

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
                Vtop___024root___ico_sequent__TOP__0(vlSelf);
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

void Vtop___024root___ico_sequent__TOP__0(Vtop___024root* vlSelf) {
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vtop___024root___ico_sequent__TOP__0\n"); );
    Vtop__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    auto& vlSelfRef = std::ref(*vlSelf).get();
    // Locals
    VlWide<3>/*95:0*/ __Vtemp_2;
    VlWide<3>/*95:0*/ __Vtemp_4;
    VlWide<3>/*95:0*/ __Vtemp_5;
    VlWide<3>/*95:0*/ __Vtemp_7;
    VlWide<3>/*95:0*/ __Vtemp_9;
    // Body
    vlSelfRef.fixed_pt_add__DOT__X[0U] = vlSelfRef.X[0U];
    vlSelfRef.fixed_pt_add__DOT__X[1U] = vlSelfRef.X[1U];
    vlSelfRef.fixed_pt_add__DOT__X[2U] = vlSelfRef.X[2U];
    vlSelfRef.fixed_pt_add__DOT__Y = vlSelfRef.Y;
    VL_EXTENDS_WW(91,70, __Vtemp_2, vlSelfRef.fixed_pt_add__DOT__X);
    vlSelfRef.fixed_pt_add__DOT__x_aligned[0U] = __Vtemp_2[0U];
    vlSelfRef.fixed_pt_add__DOT__x_aligned[1U] = __Vtemp_2[1U];
    vlSelfRef.fixed_pt_add__DOT__x_aligned[2U] = (0x07ffffffU 
                                                  & __Vtemp_2[2U]);
    VL_EXTENDS_WQ(91,40, __Vtemp_4, vlSelfRef.fixed_pt_add__DOT__Y);
    VL_SHIFTL_WWI(91,91,32, __Vtemp_5, __Vtemp_4, 0x00000032U);
    vlSelfRef.fixed_pt_add__DOT__y_aligned[0U] = __Vtemp_5[0U];
    vlSelfRef.fixed_pt_add__DOT__y_aligned[1U] = __Vtemp_5[1U];
    vlSelfRef.fixed_pt_add__DOT__y_aligned[2U] = (0x07ffffffU 
                                                  & __Vtemp_5[2U]);
    VL_SUB_W(3, __Vtemp_7, vlSelfRef.fixed_pt_add__DOT__x_aligned, vlSelfRef.fixed_pt_add__DOT__y_aligned);
    vlSelfRef.fixed_pt_add__DOT__sum[0U] = __Vtemp_7[0U];
    vlSelfRef.fixed_pt_add__DOT__sum[1U] = __Vtemp_7[1U];
    vlSelfRef.fixed_pt_add__DOT__sum[2U] = (0x07ffffffU 
                                            & __Vtemp_7[2U]);
    vlSelfRef.fixed_pt_add__DOT__sum_resize__DOT__X[0U] 
        = vlSelfRef.fixed_pt_add__DOT__sum[0U];
    vlSelfRef.fixed_pt_add__DOT__sum_resize__DOT__X[1U] 
        = vlSelfRef.fixed_pt_add__DOT__sum[1U];
    vlSelfRef.fixed_pt_add__DOT__sum_resize__DOT__X[2U] 
        = vlSelfRef.fixed_pt_add__DOT__sum[2U];
    VL_SHIFTRS_WWI(91,91,32, __Vtemp_9, vlSelfRef.fixed_pt_add__DOT__sum_resize__DOT__X, 0x0000001aU);
    vlSelfRef.fixed_pt_add__DOT__sum_resize__DOT__t[0U] 
        = __Vtemp_9[0U];
    vlSelfRef.fixed_pt_add__DOT__sum_resize__DOT__t[1U] 
        = __Vtemp_9[1U];
    vlSelfRef.fixed_pt_add__DOT__sum_resize__DOT__t[2U] 
        = (0x07ffffffU & __Vtemp_9[2U]);
    vlSelfRef.fixed_pt_add__DOT__sum_resize__DOT__Z 
        = (((QData)((IData)(vlSelfRef.fixed_pt_add__DOT__sum_resize__DOT__t[1U])) 
            << 0x00000020U) | (QData)((IData)(vlSelfRef.fixed_pt_add__DOT__sum_resize__DOT__t[0U])));
    vlSelfRef.fixed_pt_add__DOT__sum_resize__DOT__g_overflow_check__DOT__top_bits 
        = (0x0fffffffU & ((vlSelfRef.fixed_pt_add__DOT__sum_resize__DOT__t[2U] 
                           << 1U) | (vlSelfRef.fixed_pt_add__DOT__sum_resize__DOT__t[1U] 
                                     >> 0x0000001fU)));
    vlSelfRef.fixed_pt_add__DOT__Z = vlSelfRef.fixed_pt_add__DOT__sum_resize__DOT__Z;
    vlSelfRef.fixed_pt_add__DOT__sum_resize__DOT__OVERFLOW 
        = (1U & (~ ((~ (0U != vlSelfRef.fixed_pt_add__DOT__sum_resize__DOT__g_overflow_check__DOT__top_bits)) 
                    | (0x0fffffffU == vlSelfRef.fixed_pt_add__DOT__sum_resize__DOT__g_overflow_check__DOT__top_bits))));
    vlSelfRef.Z = vlSelfRef.fixed_pt_add__DOT__Z;
    vlSelfRef.fixed_pt_add__DOT__overflow = vlSelfRef.fixed_pt_add__DOT__sum_resize__DOT__OVERFLOW;
    vlSelfRef.overflow = vlSelfRef.fixed_pt_add__DOT__overflow;
}

#ifdef VL_DEBUG
void Vtop___024root___eval_debug_assertions(Vtop___024root* vlSelf) {
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vtop___024root___eval_debug_assertions\n"); );
    Vtop__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    auto& vlSelfRef = std::ref(*vlSelf).get();
    // Body
    if (VL_UNLIKELY(((vlSelfRef.X[2U] & 0xffffffc0U)))) {
        Verilated::overWidthError("X");
    }
    if (VL_UNLIKELY(((vlSelfRef.Y & 0ULL)))) {
        Verilated::overWidthError("Y");
    }
}
#endif  // VL_DEBUG
