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
    VL_OUT8(Z,3,0);
    VL_OUT8(overflow,0,0);
    CData/*3:0*/ fixed_pt_mult__DOT__X;
    CData/*3:0*/ fixed_pt_mult__DOT__Y;
    CData/*3:0*/ fixed_pt_mult__DOT__Z;
    CData/*0:0*/ fixed_pt_mult__DOT__overflow;
    CData/*7:0*/ fixed_pt_mult__DOT__product;
    CData/*7:0*/ fixed_pt_mult__DOT__product_resize__DOT__X;
    CData/*3:0*/ fixed_pt_mult__DOT__product_resize__DOT__Z;
    CData/*0:0*/ fixed_pt_mult__DOT__product_resize__DOT__OVERFLOW;
    CData/*7:0*/ fixed_pt_mult__DOT__product_resize__DOT__t;
    CData/*4:0*/ fixed_pt_mult__DOT__product_resize__DOT__g_overflow_check__DOT__top_bits;
    VlUnpacked<QData/*63:0*/, 1> __VstlTriggered;
    VlUnpacked<QData/*63:0*/, 1> __VicoTriggered;

    // INTERNAL VARIABLES
    Vtop__Syms* vlSymsp;
    const char* vlNamep;

    // PARAMETERS
    static constexpr IData/*31:0*/ fixed_pt_mult__DOT__WIDTH_X = 4U;
    static constexpr IData/*31:0*/ fixed_pt_mult__DOT__FRAC_WIDTH_X = 2U;
    static constexpr IData/*31:0*/ fixed_pt_mult__DOT__WIDTH_Y = 4U;
    static constexpr IData/*31:0*/ fixed_pt_mult__DOT__FRAC_WIDTH_Y = 2U;
    static constexpr IData/*31:0*/ fixed_pt_mult__DOT__WIDTH_Z = 4U;
    static constexpr IData/*31:0*/ fixed_pt_mult__DOT__FRAC_WIDTH_Z = 1U;
    static constexpr IData/*31:0*/ fixed_pt_mult__DOT__WIDTH_PRODUCT = 8U;
    static constexpr IData/*31:0*/ fixed_pt_mult__DOT__FRAC_WIDTH_PRODUCT = 4U;
    static constexpr IData/*31:0*/ fixed_pt_mult__DOT__product_resize__DOT__WIDTH_X = 8U;
    static constexpr IData/*31:0*/ fixed_pt_mult__DOT__product_resize__DOT__FRAC_WIDTH_X = 4U;
    static constexpr IData/*31:0*/ fixed_pt_mult__DOT__product_resize__DOT__WIDTH_Z = 4U;
    static constexpr IData/*31:0*/ fixed_pt_mult__DOT__product_resize__DOT__FRAC_WIDTH_Z = 1U;
    static constexpr IData/*31:0*/ fixed_pt_mult__DOT__product_resize__DOT__SHIFT = 3U;
    static constexpr IData/*31:0*/ fixed_pt_mult__DOT__product_resize__DOT__WIDTH_T = 8U;
    static constexpr IData/*31:0*/ fixed_pt_mult__DOT__product_resize__DOT__INT_WIDTH_X = 4U;
    static constexpr IData/*31:0*/ fixed_pt_mult__DOT__product_resize__DOT__INT_WIDTH_Z = 3U;

    // CONSTRUCTORS
    Vtop___024root(Vtop__Syms* symsp, const char* namep);
    ~Vtop___024root();
    VL_UNCOPYABLE(Vtop___024root);

    // INTERNAL METHODS
    void __Vconfigure(bool first);
};


#endif  // guard
