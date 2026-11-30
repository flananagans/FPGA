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
    VL_OUT8(OVERFLOW,0,0);
    CData/*0:0*/ fixed_pt_resize__DOT__OVERFLOW;
    VL_IN16(X,15,0);
    SData/*15:0*/ fixed_pt_resize__DOT__X;
    VL_OUT(Z,23,0);
    IData/*23:0*/ fixed_pt_resize__DOT__Z;
    IData/*21:0*/ fixed_pt_resize__DOT__t;
    VlUnpacked<QData/*63:0*/, 1> __VstlTriggered;
    VlUnpacked<QData/*63:0*/, 1> __VicoTriggered;

    // INTERNAL VARIABLES
    Vtop__Syms* vlSymsp;
    const char* vlNamep;

    // PARAMETERS
    static constexpr IData/*31:0*/ fixed_pt_resize__DOT__WIDTH_X = 0x00000010U;
    static constexpr IData/*31:0*/ fixed_pt_resize__DOT__FRAC_WIDTH_X = 0x0000000eU;
    static constexpr IData/*31:0*/ fixed_pt_resize__DOT__WIDTH_Z = 0x00000018U;
    static constexpr IData/*31:0*/ fixed_pt_resize__DOT__FRAC_WIDTH_Z = 0x00000014U;
    static constexpr IData/*31:0*/ fixed_pt_resize__DOT__SHIFT = 0xfffffffaU;
    static constexpr IData/*31:0*/ fixed_pt_resize__DOT__WIDTH_T = 0x00000016U;
    static constexpr IData/*31:0*/ fixed_pt_resize__DOT__INT_WIDTH_X = 2U;
    static constexpr IData/*31:0*/ fixed_pt_resize__DOT__INT_WIDTH_Z = 4U;

    // CONSTRUCTORS
    Vtop___024root(Vtop__Syms* symsp, const char* namep);
    ~Vtop___024root();
    VL_UNCOPYABLE(Vtop___024root);

    // INTERNAL METHODS
    void __Vconfigure(bool first);
};


#endif  // guard
