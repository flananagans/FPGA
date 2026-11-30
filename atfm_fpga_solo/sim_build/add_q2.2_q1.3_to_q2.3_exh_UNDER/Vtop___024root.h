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
    VL_IN8(X,3,0);
    VL_IN8(Y,3,0);
    VL_OUT8(Z,4,0);
    VL_OUT8(overflow,0,0);
    CData/*3:0*/ fixed_pt_add__DOT__X;
    CData/*3:0*/ fixed_pt_add__DOT__Y;
    CData/*4:0*/ fixed_pt_add__DOT__Z;
    CData/*0:0*/ fixed_pt_add__DOT__overflow;
    CData/*5:0*/ fixed_pt_add__DOT__x_aligned;
    CData/*5:0*/ fixed_pt_add__DOT__y_aligned;
    CData/*5:0*/ fixed_pt_add__DOT__sum;
    CData/*5:0*/ fixed_pt_add__DOT__sum_resize__DOT__X;
    CData/*4:0*/ fixed_pt_add__DOT__sum_resize__DOT__Z;
    CData/*0:0*/ fixed_pt_add__DOT__sum_resize__DOT__OVERFLOW;
    CData/*5:0*/ fixed_pt_add__DOT__sum_resize__DOT__t;
    CData/*1:0*/ fixed_pt_add__DOT__sum_resize__DOT__g_overflow_check__DOT__top_bits;
    VlUnpacked<QData/*63:0*/, 1> __VstlTriggered;
    VlUnpacked<QData/*63:0*/, 1> __VicoTriggered;

    // INTERNAL VARIABLES
    Vtop__Syms* vlSymsp;
    const char* vlNamep;

    // PARAMETERS
    static constexpr CData/*0:0*/ fixed_pt_add__DOT__SUBTRACT = 0U;
    static constexpr IData/*31:0*/ fixed_pt_add__DOT__WIDTH_X = 4U;
    static constexpr IData/*31:0*/ fixed_pt_add__DOT__FRAC_WIDTH_X = 2U;
    static constexpr IData/*31:0*/ fixed_pt_add__DOT__WIDTH_Y = 4U;
    static constexpr IData/*31:0*/ fixed_pt_add__DOT__FRAC_WIDTH_Y = 3U;
    static constexpr IData/*31:0*/ fixed_pt_add__DOT__WIDTH_Z = 5U;
    static constexpr IData/*31:0*/ fixed_pt_add__DOT__FRAC_WIDTH_Z = 3U;
    static constexpr IData/*31:0*/ fixed_pt_add__DOT__FRAC_WIDTH_SUM = 3U;
    static constexpr IData/*31:0*/ fixed_pt_add__DOT__INT_WIDTH_X = 2U;
    static constexpr IData/*31:0*/ fixed_pt_add__DOT__INT_WIDTH_Y = 1U;
    static constexpr IData/*31:0*/ fixed_pt_add__DOT__INT_WIDTH_SUM = 3U;
    static constexpr IData/*31:0*/ fixed_pt_add__DOT__WIDTH_SUM = 6U;
    static constexpr IData/*31:0*/ fixed_pt_add__DOT__sum_resize__DOT__WIDTH_X = 6U;
    static constexpr IData/*31:0*/ fixed_pt_add__DOT__sum_resize__DOT__FRAC_WIDTH_X = 3U;
    static constexpr IData/*31:0*/ fixed_pt_add__DOT__sum_resize__DOT__WIDTH_Z = 5U;
    static constexpr IData/*31:0*/ fixed_pt_add__DOT__sum_resize__DOT__FRAC_WIDTH_Z = 3U;
    static constexpr IData/*31:0*/ fixed_pt_add__DOT__sum_resize__DOT__SHIFT = 0U;
    static constexpr IData/*31:0*/ fixed_pt_add__DOT__sum_resize__DOT__WIDTH_T = 6U;
    static constexpr IData/*31:0*/ fixed_pt_add__DOT__sum_resize__DOT__INT_WIDTH_X = 3U;
    static constexpr IData/*31:0*/ fixed_pt_add__DOT__sum_resize__DOT__INT_WIDTH_Z = 2U;

    // CONSTRUCTORS
    Vtop___024root(Vtop__Syms* symsp, const char* namep);
    ~Vtop___024root();
    VL_UNCOPYABLE(Vtop___024root);

    // INTERNAL METHODS
    void __Vconfigure(bool first);
};


#endif  // guard
