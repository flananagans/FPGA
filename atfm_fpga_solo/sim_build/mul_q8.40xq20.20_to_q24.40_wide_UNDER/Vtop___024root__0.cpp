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
    VlWide<3>/*95:0*/ __Vtemp_3;
    VlWide<3>/*95:0*/ __Vtemp_4;
    VlWide<3>/*95:0*/ __Vtemp_6;
    VlWide<3>/*95:0*/ __Vtemp_7;
    VlWide<3>/*95:0*/ __Vtemp_8;
    VlWide<3>/*95:0*/ __Vtemp_10;
    // Body
    vlSelfRef.fixed_pt_mult__DOT__X = vlSelfRef.X;
    vlSelfRef.fixed_pt_mult__DOT__Y = vlSelfRef.Y;
    VL_EXTENDS_WQ(88,48, __Vtemp_3, vlSelfRef.fixed_pt_mult__DOT__X);
    __Vtemp_4[0U] = __Vtemp_3[0U];
    __Vtemp_4[1U] = __Vtemp_3[1U];
    __Vtemp_4[2U] = (0x00ffffffU & __Vtemp_3[2U]);
    VL_EXTENDS_WQ(88,40, __Vtemp_6, vlSelfRef.fixed_pt_mult__DOT__Y);
    __Vtemp_7[0U] = __Vtemp_6[0U];
    __Vtemp_7[1U] = __Vtemp_6[1U];
    __Vtemp_7[2U] = (0x00ffffffU & __Vtemp_6[2U]);
    VL_MULS_WWW(88, __Vtemp_8, __Vtemp_4, __Vtemp_7);
    vlSelfRef.fixed_pt_mult__DOT__product[0U] = __Vtemp_8[0U];
    vlSelfRef.fixed_pt_mult__DOT__product[1U] = __Vtemp_8[1U];
    vlSelfRef.fixed_pt_mult__DOT__product[2U] = (0x00ffffffU 
                                                 & __Vtemp_8[2U]);
    vlSelfRef.fixed_pt_mult__DOT__product_resize__DOT__X[0U] 
        = vlSelfRef.fixed_pt_mult__DOT__product[0U];
    vlSelfRef.fixed_pt_mult__DOT__product_resize__DOT__X[1U] 
        = vlSelfRef.fixed_pt_mult__DOT__product[1U];
    vlSelfRef.fixed_pt_mult__DOT__product_resize__DOT__X[2U] 
        = vlSelfRef.fixed_pt_mult__DOT__product[2U];
    VL_SHIFTRS_WWI(88,88,32, __Vtemp_10, vlSelfRef.fixed_pt_mult__DOT__product_resize__DOT__X, 0x00000014U);
    vlSelfRef.fixed_pt_mult__DOT__product_resize__DOT__t[0U] 
        = __Vtemp_10[0U];
    vlSelfRef.fixed_pt_mult__DOT__product_resize__DOT__t[1U] 
        = __Vtemp_10[1U];
    vlSelfRef.fixed_pt_mult__DOT__product_resize__DOT__t[2U] 
        = (0x00ffffffU & __Vtemp_10[2U]);
    vlSelfRef.fixed_pt_mult__DOT__product_resize__DOT__Z 
        = (((QData)((IData)(vlSelfRef.fixed_pt_mult__DOT__product_resize__DOT__t[1U])) 
            << 0x00000020U) | (QData)((IData)(vlSelfRef.fixed_pt_mult__DOT__product_resize__DOT__t[0U])));
    vlSelfRef.fixed_pt_mult__DOT__product_resize__DOT__g_overflow_check__DOT__top_bits 
        = (0x01ffffffU & ((vlSelfRef.fixed_pt_mult__DOT__product_resize__DOT__t[2U] 
                           << 1U) | (vlSelfRef.fixed_pt_mult__DOT__product_resize__DOT__t[1U] 
                                     >> 0x0000001fU)));
    vlSelfRef.fixed_pt_mult__DOT__Z = vlSelfRef.fixed_pt_mult__DOT__product_resize__DOT__Z;
    vlSelfRef.fixed_pt_mult__DOT__product_resize__DOT__OVERFLOW 
        = (1U & (~ ((~ (0U != vlSelfRef.fixed_pt_mult__DOT__product_resize__DOT__g_overflow_check__DOT__top_bits)) 
                    | (0x01ffffffU == vlSelfRef.fixed_pt_mult__DOT__product_resize__DOT__g_overflow_check__DOT__top_bits))));
    vlSelfRef.Z = vlSelfRef.fixed_pt_mult__DOT__Z;
    vlSelfRef.fixed_pt_mult__DOT__overflow = vlSelfRef.fixed_pt_mult__DOT__product_resize__DOT__OVERFLOW;
    vlSelfRef.overflow = vlSelfRef.fixed_pt_mult__DOT__overflow;
}

#ifdef VL_DEBUG
void Vtop___024root___eval_debug_assertions(Vtop___024root* vlSelf) {
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vtop___024root___eval_debug_assertions\n"); );
    Vtop__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    auto& vlSelfRef = std::ref(*vlSelf).get();
    // Body
    if (VL_UNLIKELY(((vlSelfRef.X & 0ULL)))) {
        Verilated::overWidthError("X");
    }
    if (VL_UNLIKELY(((vlSelfRef.Y & 0ULL)))) {
        Verilated::overWidthError("Y");
    }
}
#endif  // VL_DEBUG
