// Verilated -*- C++ -*-
// DESCRIPTION: Verilator output: Design implementation internals
// See Vtop.h for the primary calling header

#include "Vtop__pch.h"

VL_ATTR_COLD void Vtop___024root___eval_static(Vtop___024root* vlSelf) {
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vtop___024root___eval_static\n"); );
    Vtop__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    auto& vlSelfRef = std::ref(*vlSelf).get();
}

VL_ATTR_COLD void Vtop___024root___eval_initial(Vtop___024root* vlSelf) {
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vtop___024root___eval_initial\n"); );
    Vtop__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    auto& vlSelfRef = std::ref(*vlSelf).get();
}

#ifdef VL_DEBUG
VL_ATTR_COLD void Vtop___024root___dump_triggers__stl(const VlUnpacked<QData/*63:0*/, 1> &triggers, const std::string &tag);
#endif  // VL_DEBUG
VL_ATTR_COLD bool Vtop___024root___trigger_anySet__stl(const VlUnpacked<QData/*63:0*/, 1> &in);

VL_ATTR_COLD bool Vtop___024root___eval_stl(Vtop___024root* vlSelf, CData/*0:0*/ firstIteration) {
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vtop___024root___eval_stl\n"); );
    Vtop__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    auto& vlSelfRef = std::ref(*vlSelf).get();
    // Locals
    CData/*0:0*/ __VstlExecute;
    // Body
    vlSelfRef.__VstlTriggered[0U] = ((0xfffffffffffffffeULL 
                                      & vlSelfRef.__VstlTriggered[0U]) 
                                     | (IData)((IData)(firstIteration)));
#ifdef VL_DEBUG
    if (VL_UNLIKELY(vlSymsp->_vm_contextp__->debug())) {
        Vtop___024root___dump_triggers__stl(vlSelfRef.__VstlTriggered, "stl"s);
    }
#endif
    __VstlExecute = Vtop___024root___trigger_anySet__stl(vlSelfRef.__VstlTriggered);
    if (__VstlExecute) {
        {
            // Inlined CFunc: _eval_body__stl
            if ((1ULL & vlSelfRef.__VstlTriggered[0U])) {
                {
                    // Inlined CFunc: _ico_sequent__TOP__0
                    vlSelfRef.fixed_pt_add__DOT__X 
                        = vlSelfRef.X;
                    vlSelfRef.fixed_pt_add__DOT__Y 
                        = vlSelfRef.Y;
                    vlSelfRef.fixed_pt_add__DOT__x_aligned 
                        = (0x0001ffffU & VL_EXTENDS_II(17,16, (IData)(vlSelfRef.fixed_pt_add__DOT__X)));
                    vlSelfRef.fixed_pt_add__DOT__y_aligned 
                        = (0x0001ffffU & VL_EXTENDS_II(17,16, (IData)(vlSelfRef.fixed_pt_add__DOT__Y)));
                    vlSelfRef.fixed_pt_add__DOT__sum 
                        = (0x0001ffffU & (vlSelfRef.fixed_pt_add__DOT__x_aligned 
                                          + vlSelfRef.fixed_pt_add__DOT__y_aligned));
                    vlSelfRef.fixed_pt_add__DOT__sum_resize__DOT__X 
                        = vlSelfRef.fixed_pt_add__DOT__sum;
                    vlSelfRef.fixed_pt_add__DOT__sum_resize__DOT__t 
                        = (0x0007ffffU & (VL_EXTENDS_II(19,17, vlSelfRef.fixed_pt_add__DOT__sum_resize__DOT__X) 
                                          << 2U));
                    vlSelfRef.fixed_pt_add__DOT__sum_resize__DOT__Z 
                        = (0x0000ffffU & vlSelfRef.fixed_pt_add__DOT__sum_resize__DOT__t);
                    vlSelfRef.fixed_pt_add__DOT__sum_resize__DOT__g_overflow_check__DOT__top_bits 
                        = (0x0000000fU & (vlSelfRef.fixed_pt_add__DOT__sum_resize__DOT__t 
                                          >> 0x0000000fU));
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
    return (__VstlExecute);
}

VL_ATTR_COLD void Vtop___024root___eval_dump_triggers__stl(Vtop___024root* vlSelf) {
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vtop___024root___eval_dump_triggers__stl\n"); );
    Vtop__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    auto& vlSelfRef = std::ref(*vlSelf).get();
    // Body
#ifdef VL_DEBUG
    Vtop___024root___dump_triggers__stl(vlSelfRef.__VstlTriggered, "stl"s);
#endif
}

#ifdef VL_DEBUG
VL_ATTR_COLD void Vtop___024root___dump_triggers__ico(const VlUnpacked<QData/*63:0*/, 1> &triggers, const std::string &tag);
#endif  // VL_DEBUG

VL_ATTR_COLD void Vtop___024root___eval_dump_triggers__ico(Vtop___024root* vlSelf) {
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vtop___024root___eval_dump_triggers__ico\n"); );
    Vtop__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    auto& vlSelfRef = std::ref(*vlSelf).get();
    // Body
#ifdef VL_DEBUG
    Vtop___024root___dump_triggers__ico(vlSelfRef.__VicoTriggered, "ico"s);
#endif
}

VL_ATTR_COLD void Vtop___024root___eval_dump_triggers__act(Vtop___024root* vlSelf) {
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vtop___024root___eval_dump_triggers__act\n"); );
    Vtop__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    auto& vlSelfRef = std::ref(*vlSelf).get();
}

VL_ATTR_COLD void Vtop___024root___eval_dump_triggers__nba(Vtop___024root* vlSelf) {
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vtop___024root___eval_dump_triggers__nba\n"); );
    Vtop__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    auto& vlSelfRef = std::ref(*vlSelf).get();
}

VL_ATTR_COLD void Vtop___024root___eval_dump_triggers__obs(Vtop___024root* vlSelf) {
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vtop___024root___eval_dump_triggers__obs\n"); );
    Vtop__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    auto& vlSelfRef = std::ref(*vlSelf).get();
}

VL_ATTR_COLD void Vtop___024root___eval_dump_triggers__react(Vtop___024root* vlSelf) {
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vtop___024root___eval_dump_triggers__react\n"); );
    Vtop__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    auto& vlSelfRef = std::ref(*vlSelf).get();
}

VL_ATTR_COLD void Vtop___024root___eval_final(Vtop___024root* vlSelf) {
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vtop___024root___eval_final\n"); );
    Vtop__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    auto& vlSelfRef = std::ref(*vlSelf).get();
}

#ifdef VL_DEBUG
VL_ATTR_COLD void Vtop___024root___dump_triggers__stl(const VlUnpacked<QData/*63:0*/, 1> &triggers, const std::string &tag) {
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vtop___024root___dump_triggers__stl\n"); );
    // Body
    if ((1U & (~ (IData)(Vtop___024root___trigger_anySet__stl(triggers))))) {
        VL_DBG_MSGS("         No '" + tag + "' region triggers active\n");
    }
    if ((1U & (IData)(triggers[0U]))) {
        VL_DBG_MSGS("         '" + tag + "' region trigger index 0 is active: Internal 'stl' trigger - first iteration\n");
    }
}
#endif  // VL_DEBUG

VL_ATTR_COLD bool Vtop___024root___trigger_anySet__stl(const VlUnpacked<QData/*63:0*/, 1> &in) {
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vtop___024root___trigger_anySet__stl\n"); );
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

bool Vtop___024root___trigger_anySet__ico(const VlUnpacked<QData/*63:0*/, 1> &in);

#ifdef VL_DEBUG
VL_ATTR_COLD void Vtop___024root___dump_triggers__ico(const VlUnpacked<QData/*63:0*/, 1> &triggers, const std::string &tag) {
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vtop___024root___dump_triggers__ico\n"); );
    // Body
    if ((1U & (~ (IData)(Vtop___024root___trigger_anySet__ico(triggers))))) {
        VL_DBG_MSGS("         No '" + tag + "' region triggers active\n");
    }
    if ((1U & (IData)(triggers[0U]))) {
        VL_DBG_MSGS("         '" + tag + "' region trigger index 0 is active: Internal 'ico' trigger - first iteration\n");
    }
}
#endif  // VL_DEBUG

VL_ATTR_COLD void Vtop___024root___ctor_var_reset(Vtop___024root* vlSelf) {
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vtop___024root___ctor_var_reset\n"); );
    Vtop__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    auto& vlSelfRef = std::ref(*vlSelf).get();
    // Body
    const uint64_t __VscopeHash = VL_MURMUR64_HASH(vlSelf->vlNamep);
    vlSelf->X = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 16961793518281001049ull);
    vlSelf->Y = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 4918752717281726814ull);
    vlSelf->Z = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 4398759943034541363ull);
    vlSelf->overflow = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 16341344440165733293ull);
    vlSelf->fixed_pt_add__DOT__X = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 2008706873527819470ull);
    vlSelf->fixed_pt_add__DOT__Y = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 1895601779651126538ull);
    vlSelf->fixed_pt_add__DOT__Z = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 3942095865438215670ull);
    vlSelf->fixed_pt_add__DOT__overflow = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 2185005189898345823ull);
    vlSelf->fixed_pt_add__DOT__x_aligned = VL_SCOPED_RAND_RESET_I(17, __VscopeHash, 8993219781274588940ull);
    vlSelf->fixed_pt_add__DOT__y_aligned = VL_SCOPED_RAND_RESET_I(17, __VscopeHash, 18238615885562498720ull);
    vlSelf->fixed_pt_add__DOT__sum = VL_SCOPED_RAND_RESET_I(17, __VscopeHash, 3036440806879672463ull);
    vlSelf->fixed_pt_add__DOT__sum_resize__DOT__X = VL_SCOPED_RAND_RESET_I(17, __VscopeHash, 4100166140429670828ull);
    vlSelf->fixed_pt_add__DOT__sum_resize__DOT__Z = VL_SCOPED_RAND_RESET_I(16, __VscopeHash, 8652397808257953743ull);
    vlSelf->fixed_pt_add__DOT__sum_resize__DOT__OVERFLOW = VL_SCOPED_RAND_RESET_I(1, __VscopeHash, 14717753783979780457ull);
    vlSelf->fixed_pt_add__DOT__sum_resize__DOT__t = VL_SCOPED_RAND_RESET_I(19, __VscopeHash, 3301181522745646291ull);
    vlSelf->fixed_pt_add__DOT__sum_resize__DOT__g_overflow_check__DOT__top_bits = VL_SCOPED_RAND_RESET_I(4, __VscopeHash, 6713516887928126596ull);
    for (int __Vi0 = 0; __Vi0 < 1; ++__Vi0) {
        vlSelf->__VstlTriggered[__Vi0] = 0;
    }
    for (int __Vi0 = 0; __Vi0 < 1; ++__Vi0) {
        vlSelf->__VicoTriggered[__Vi0] = 0;
    }
}
