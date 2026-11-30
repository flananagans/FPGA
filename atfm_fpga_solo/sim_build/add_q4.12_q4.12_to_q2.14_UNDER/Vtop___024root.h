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
    CData/*3:0*/ fixed_pt_add__DOT__sum_resize__DOT__g_overflow_check__DOT__top_bits;
    VL_IN16(X,15,0);
    VL_IN16(Y,15,0);
    VL_OUT16(Z,15,0);
    SData/*15:0*/ fixed_pt_add__DOT__X;
    SData/*15:0*/ fixed_pt_add__DOT__Y;
    SData/*15:0*/ fixed_pt_add__DOT__Z;
    SData/*15:0*/ fixed_pt_add__DOT__sum_resize__DOT__Z;
    IData/*16:0*/ fixed_pt_add__DOT__x_aligned;
    IData/*16:0*/ fixed_pt_add__DOT__y_aligned;
    IData/*16:0*/ fixed_pt_add__DOT__sum;
    IData/*16:0*/ fixed_pt_add__DOT__sum_resize__DOT__X;
    IData/*18:0*/ fixed_pt_add__DOT__sum_resize__DOT__t;
    VlUnpacked<QData/*63:0*/, 1> __VstlTriggered;
    VlUnpacked<QData/*63:0*/, 1> __VicoTriggered;

    // INTERNAL VARIABLES
    Vtop__Syms* vlSymsp;
    const char* vlNamep;

    // PARAMETERS
    static constexpr CData/*0:0*/ fixed_pt_add__DOT__SUBTRACT = 0U;
    static constexpr IData/*31:0*/ fixed_pt_add__DOT__WIDTH_X = 0x00000010U;
    static constexpr IData/*31:0*/ fixed_pt_add__DOT__FRAC_WIDTH_X = 0x0000000cU;
    static constexpr IData/*31:0*/ fixed_pt_add__DOT__WIDTH_Y = 0x00000010U;
    static constexpr IData/*31:0*/ fixed_pt_add__DOT__FRAC_WIDTH_Y = 0x0000000cU;
    static constexpr IData/*31:0*/ fixed_pt_add__DOT__WIDTH_Z = 0x00000010U;
    static constexpr IData/*31:0*/ fixed_pt_add__DOT__FRAC_WIDTH_Z = 0x0000000eU;
    static constexpr IData/*31:0*/ fixed_pt_add__DOT__FRAC_WIDTH_SUM = 0x0000000cU;
    static constexpr IData/*31:0*/ fixed_pt_add__DOT__INT_WIDTH_X = 4U;
    static constexpr IData/*31:0*/ fixed_pt_add__DOT__INT_WIDTH_Y = 4U;
    static constexpr IData/*31:0*/ fixed_pt_add__DOT__INT_WIDTH_SUM = 5U;
    static constexpr IData/*31:0*/ fixed_pt_add__DOT__WIDTH_SUM = 0x00000011U;
    static constexpr IData/*31:0*/ fixed_pt_add__DOT__sum_resize__DOT__WIDTH_X = 0x00000011U;
    static constexpr IData/*31:0*/ fixed_pt_add__DOT__sum_resize__DOT__FRAC_WIDTH_X = 0x0000000cU;
    static constexpr IData/*31:0*/ fixed_pt_add__DOT__sum_resize__DOT__WIDTH_Z = 0x00000010U;
    static constexpr IData/*31:0*/ fixed_pt_add__DOT__sum_resize__DOT__FRAC_WIDTH_Z = 0x0000000eU;
    static constexpr IData/*31:0*/ fixed_pt_add__DOT__sum_resize__DOT__SHIFT = 0xfffffffeU;
    static constexpr IData/*31:0*/ fixed_pt_add__DOT__sum_resize__DOT__WIDTH_T = 0x00000013U;
    static constexpr IData/*31:0*/ fixed_pt_add__DOT__sum_resize__DOT__INT_WIDTH_X = 5U;
    static constexpr IData/*31:0*/ fixed_pt_add__DOT__sum_resize__DOT__INT_WIDTH_Z = 2U;

    // CONSTRUCTORS
    Vtop___024root(Vtop__Syms* symsp, const char* namep);
    ~Vtop___024root();
    VL_UNCOPYABLE(Vtop___024root);

    // INTERNAL METHODS
    void __Vconfigure(bool first);
};


#endif  // guard
