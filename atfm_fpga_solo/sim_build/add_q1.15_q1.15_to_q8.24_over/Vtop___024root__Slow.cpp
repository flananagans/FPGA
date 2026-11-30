// Verilated -*- C++ -*-
// DESCRIPTION: Verilator output: Design implementation internals
// See Vtop.h for the primary calling header

#include "Vtop__pch.h"

// Parameter definitions for Vtop___024root
constexpr CData/*0:0*/ Vtop___024root::fixed_pt_add__DOT__SUBTRACT;
constexpr IData/*31:0*/ Vtop___024root::fixed_pt_add__DOT__WIDTH_X;
constexpr IData/*31:0*/ Vtop___024root::fixed_pt_add__DOT__FRAC_WIDTH_X;
constexpr IData/*31:0*/ Vtop___024root::fixed_pt_add__DOT__WIDTH_Y;
constexpr IData/*31:0*/ Vtop___024root::fixed_pt_add__DOT__FRAC_WIDTH_Y;
constexpr IData/*31:0*/ Vtop___024root::fixed_pt_add__DOT__WIDTH_Z;
constexpr IData/*31:0*/ Vtop___024root::fixed_pt_add__DOT__FRAC_WIDTH_Z;
constexpr IData/*31:0*/ Vtop___024root::fixed_pt_add__DOT__FRAC_WIDTH_SUM;
constexpr IData/*31:0*/ Vtop___024root::fixed_pt_add__DOT__INT_WIDTH_X;
constexpr IData/*31:0*/ Vtop___024root::fixed_pt_add__DOT__INT_WIDTH_Y;
constexpr IData/*31:0*/ Vtop___024root::fixed_pt_add__DOT__INT_WIDTH_SUM;
constexpr IData/*31:0*/ Vtop___024root::fixed_pt_add__DOT__WIDTH_SUM;
constexpr IData/*31:0*/ Vtop___024root::fixed_pt_add__DOT__sum_resize__DOT__WIDTH_X;
constexpr IData/*31:0*/ Vtop___024root::fixed_pt_add__DOT__sum_resize__DOT__FRAC_WIDTH_X;
constexpr IData/*31:0*/ Vtop___024root::fixed_pt_add__DOT__sum_resize__DOT__WIDTH_Z;
constexpr IData/*31:0*/ Vtop___024root::fixed_pt_add__DOT__sum_resize__DOT__FRAC_WIDTH_Z;
constexpr IData/*31:0*/ Vtop___024root::fixed_pt_add__DOT__sum_resize__DOT__SHIFT;
constexpr IData/*31:0*/ Vtop___024root::fixed_pt_add__DOT__sum_resize__DOT__WIDTH_T;
constexpr IData/*31:0*/ Vtop___024root::fixed_pt_add__DOT__sum_resize__DOT__INT_WIDTH_X;
constexpr IData/*31:0*/ Vtop___024root::fixed_pt_add__DOT__sum_resize__DOT__INT_WIDTH_Z;


void Vtop___024root___ctor_var_reset(Vtop___024root* vlSelf);

Vtop___024root::Vtop___024root(Vtop__Syms* symsp, const char* namep)
 {
    vlSymsp = symsp;
    vlNamep = strdup(namep);
    // Reset structure values
    Vtop___024root___ctor_var_reset(this);
}

void Vtop___024root::__Vconfigure(bool first) {
    (void)first;  // Prevent unused variable warning
}

Vtop___024root::~Vtop___024root() {
    VL_DO_DANGLING(std::free(const_cast<char*>(vlNamep)), vlNamep);
}
