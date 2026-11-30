// Verilated -*- C++ -*-
// DESCRIPTION: Verilator output: Design internal header
// See Vtop.h for the primary calling header

#ifndef VERILATED_VTOP___024ROOT_H_
#define VERILATED_VTOP___024ROOT_H_  // guard

#include "verilated.h"


class Vtop__Syms;

class alignas(VL_CACHE_LINE_BYTES) Vtop___024root final {
  public:

    // DESIGN SPECIFIC STATE
    VL_OUT8(overflow,0,0);
    CData/*0:0*/ fixed_pt_add__DOT__overflow;
    CData/*0:0*/ fixed_pt_add__DOT__sum_resize__DOT__OVERFLOW;
    VL_INW(X,69,0,3);
    VlWide<3>/*69:0*/ fixed_pt_add__DOT__X;
    VlWide<3>/*90:0*/ fixed_pt_add__DOT__x_aligned;
    VlWide<3>/*90:0*/ fixed_pt_add__DOT__y_aligned;
    VlWide<3>/*90:0*/ fixed_pt_add__DOT__sum;
    VlWide<3>/*90:0*/ fixed_pt_add__DOT__sum_resize__DOT__X;
    VlWide<3>/*90:0*/ fixed_pt_add__DOT__sum_resize__DOT__t;
    IData/*27:0*/ fixed_pt_add__DOT__sum_resize__DOT__g_overflow_check__DOT__top_bits;
    VL_IN64(Y,39,0);
    VL_OUT64(Z,63,0);
    QData/*39:0*/ fixed_pt_add__DOT__Y;
    QData/*63:0*/ fixed_pt_add__DOT__Z;
    QData/*63:0*/ fixed_pt_add__DOT__sum_resize__DOT__Z;
    VlUnpacked<QData/*63:0*/, 1> __VstlTriggered;
    VlUnpacked<QData/*63:0*/, 1> __VicoTriggered;

    // INTERNAL VARIABLES
    Vtop__Syms* vlSymsp;
    const char* vlNamep;

    // PARAMETERS
    static constexpr CData/*0:0*/ fixed_pt_add__DOT__SUBTRACT = 1U;
    static constexpr IData/*31:0*/ fixed_pt_add__DOT__WIDTH_X = 0x00000046U;
    static constexpr IData/*31:0*/ fixed_pt_add__DOT__FRAC_WIDTH_X = 0x0000003cU;
    static constexpr IData/*31:0*/ fixed_pt_add__DOT__WIDTH_Y = 0x00000028U;
    static constexpr IData/*31:0*/ fixed_pt_add__DOT__FRAC_WIDTH_Y = 0x0000000aU;
    static constexpr IData/*31:0*/ fixed_pt_add__DOT__WIDTH_Z = 0x00000040U;
    static constexpr IData/*31:0*/ fixed_pt_add__DOT__FRAC_WIDTH_Z = 0x00000022U;
    static constexpr IData/*31:0*/ fixed_pt_add__DOT__FRAC_WIDTH_SUM = 0x0000003cU;
    static constexpr IData/*31:0*/ fixed_pt_add__DOT__INT_WIDTH_X = 0x0000000aU;
    static constexpr IData/*31:0*/ fixed_pt_add__DOT__INT_WIDTH_Y = 0x0000001eU;
    static constexpr IData/*31:0*/ fixed_pt_add__DOT__INT_WIDTH_SUM = 0x0000001fU;
    static constexpr IData/*31:0*/ fixed_pt_add__DOT__WIDTH_SUM = 0x0000005bU;
    static constexpr IData/*31:0*/ fixed_pt_add__DOT__sum_resize__DOT__WIDTH_X = 0x0000005bU;
    static constexpr IData/*31:0*/ fixed_pt_add__DOT__sum_resize__DOT__FRAC_WIDTH_X = 0x0000003cU;
    static constexpr IData/*31:0*/ fixed_pt_add__DOT__sum_resize__DOT__WIDTH_Z = 0x00000040U;
    static constexpr IData/*31:0*/ fixed_pt_add__DOT__sum_resize__DOT__FRAC_WIDTH_Z = 0x00000022U;
    static constexpr IData/*31:0*/ fixed_pt_add__DOT__sum_resize__DOT__SHIFT = 0x0000001aU;
    static constexpr IData/*31:0*/ fixed_pt_add__DOT__sum_resize__DOT__WIDTH_T = 0x0000005bU;
    static constexpr IData/*31:0*/ fixed_pt_add__DOT__sum_resize__DOT__INT_WIDTH_X = 0x0000001fU;
    static constexpr IData/*31:0*/ fixed_pt_add__DOT__sum_resize__DOT__INT_WIDTH_Z = 0x0000001eU;

    // CONSTRUCTORS
    Vtop___024root(Vtop__Syms* symsp, const char* namep);
    ~Vtop___024root();
    VL_UNCOPYABLE(Vtop___024root);

    // INTERNAL METHODS
    void __Vconfigure(bool first);
};


#endif  // guard
