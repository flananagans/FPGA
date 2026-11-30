// Verilated -*- C++ -*-
// DESCRIPTION: Verilator output: Symbol table implementation internals

#include "Vtop__pch.h"

extern const VlVarTableEntry Vtop___024root__VpiVarTable0[];
extern const VlVarTableEntry Vtop___024root__VpiVarTable1[];
extern const VlVarTableEntry Vtop___024root__VpiVarTable2[];
extern const VlVarTableEntry Vtop___024root__VpiVarTable3[];
extern const VlScopeTableEntry Vtop__Syms__VpiScopeTable[];


// VPI VARIABLE/SCOPE TABLES
#if defined(__GNUC__)
# pragma GCC diagnostic push
# pragma GCC diagnostic ignored "-Winvalid-offsetof"
#endif
extern const VlVarTableEntry Vtop___024root__VpiVarTable0[] = {
    {"X", offsetof(Vtop___024root, X), VLVT_UINT16, (VLVD_IN|VLVF_PUB_RW|VLVF_SIGNED), 0, 1, {15, 0, 0, 0, 0, 0}},
    {"Y", offsetof(Vtop___024root, Y), VLVT_UINT16, (VLVD_IN|VLVF_PUB_RW|VLVF_SIGNED), 0, 1, {15, 0, 0, 0, 0, 0}},
    {"Z", offsetof(Vtop___024root, Z), VLVT_UINT16, (VLVD_OUT|VLVF_PUB_RW|VLVF_CONTINUOUSLY|VLVF_SIGNED), 0, 1, {15, 0, 0, 0, 0, 0}},
    {"overflow", offsetof(Vtop___024root, overflow), VLVT_UINT8, (VLVD_OUT|VLVF_PUB_RW|VLVF_CONTINUOUSLY), 0, 0, {0, 0, 0, 0, 0, 0}},
};
extern const VlVarTableEntry Vtop___024root__VpiVarTable1[] = {
    {"X", offsetof(Vtop___024root, fixed_pt_add__DOT__X), VLVT_UINT16, (VLVD_NODIR|VLVF_PUB_RW|VLVF_CONTINUOUSLY|VLVF_SIGNED), 0, 1, {15, 0, 0, 0, 0, 0}},
    {"Y", offsetof(Vtop___024root, fixed_pt_add__DOT__Y), VLVT_UINT16, (VLVD_NODIR|VLVF_PUB_RW|VLVF_CONTINUOUSLY|VLVF_SIGNED), 0, 1, {15, 0, 0, 0, 0, 0}},
    {"Z", offsetof(Vtop___024root, fixed_pt_add__DOT__Z), VLVT_UINT16, (VLVD_NODIR|VLVF_PUB_RW|VLVF_CONTINUOUSLY|VLVF_SIGNED), 0, 1, {15, 0, 0, 0, 0, 0}},
    {"overflow", offsetof(Vtop___024root, fixed_pt_add__DOT__overflow), VLVT_UINT8, (VLVD_NODIR|VLVF_PUB_RW|VLVF_CONTINUOUSLY), 0, 0, {0, 0, 0, 0, 0, 0}},
    {"sum", offsetof(Vtop___024root, fixed_pt_add__DOT__sum), VLVT_UINT32, (VLVD_NODIR|VLVF_PUB_RW|VLVF_CONTINUOUSLY|VLVF_SIGNED), 0, 1, {16, 0, 0, 0, 0, 0}},
    {"x_aligned", offsetof(Vtop___024root, fixed_pt_add__DOT__x_aligned), VLVT_UINT32, (VLVD_NODIR|VLVF_PUB_RW|VLVF_CONTINUOUSLY|VLVF_SIGNED), 0, 1, {16, 0, 0, 0, 0, 0}},
    {"y_aligned", offsetof(Vtop___024root, fixed_pt_add__DOT__y_aligned), VLVT_UINT32, (VLVD_NODIR|VLVF_PUB_RW|VLVF_CONTINUOUSLY|VLVF_SIGNED), 0, 1, {16, 0, 0, 0, 0, 0}},
};
extern const VlVarTableEntry Vtop___024root__VpiVarTable2[] = {
    {"OVERFLOW", offsetof(Vtop___024root, fixed_pt_add__DOT__sum_resize__DOT__OVERFLOW), VLVT_UINT8, (VLVD_NODIR|VLVF_PUB_RW|VLVF_CONTINUOUSLY), 0, 0, {0, 0, 0, 0, 0, 0}},
    {"X", offsetof(Vtop___024root, fixed_pt_add__DOT__sum_resize__DOT__X), VLVT_UINT32, (VLVD_NODIR|VLVF_PUB_RW|VLVF_CONTINUOUSLY|VLVF_SIGNED), 0, 1, {16, 0, 0, 0, 0, 0}},
    {"Z", offsetof(Vtop___024root, fixed_pt_add__DOT__sum_resize__DOT__Z), VLVT_UINT16, (VLVD_NODIR|VLVF_PUB_RW|VLVF_CONTINUOUSLY|VLVF_SIGNED), 0, 1, {15, 0, 0, 0, 0, 0}},
    {"t", offsetof(Vtop___024root, fixed_pt_add__DOT__sum_resize__DOT__t), VLVT_UINT32, (VLVD_NODIR|VLVF_PUB_RW|VLVF_CONTINUOUSLY|VLVF_SIGNED), 0, 1, {18, 0, 0, 0, 0, 0}},
};
extern const VlVarTableEntry Vtop___024root__VpiVarTable3[] = {
    {"top_bits", offsetof(Vtop___024root, fixed_pt_add__DOT__sum_resize__DOT__g_overflow_check__DOT__top_bits), VLVT_UINT8, (VLVD_NODIR|VLVF_PUB_RW|VLVF_CONTINUOUSLY), 0, 1, {3, 0, 0, 0, 0, 0}},
};
extern const VlScopeTableEntry Vtop__Syms__VpiScopeTable[] = {
    {offsetof(Vtop__Syms, __Vscopep_TOP), "TOP", "TOP", "<null>", 0, VerilatedScope::SCOPE_OTHER},
    {offsetof(Vtop__Syms, __Vscopep_fixed_pt_add), "fixed_pt_add", "fixed_pt_add", "fixed_pt_add", -12, VerilatedScope::SCOPE_MODULE},
    {offsetof(Vtop__Syms, __Vscopep_fixed_pt_add__sum_resize), "fixed_pt_add.sum_resize", "sum_resize", "fixed_pt_resize", -12, VerilatedScope::SCOPE_MODULE},
    {offsetof(Vtop__Syms, __Vscopep_fixed_pt_add__sum_resize__g_overflow_check), "fixed_pt_add.sum_resize.g_overflow_check", "g_overflow_check", "<null>", -12, VerilatedScope::SCOPE_OTHER},
};
#if defined(__GNUC__)
# pragma GCC diagnostic pop
#endif
Vtop__Syms::Vtop__Syms(VerilatedContext* contextp, const char* namep, Vtop* modelp)
    : VerilatedSyms{contextp}
    // Setup internal state of the Syms class
    , __Vm_modelp{modelp}
    , __Vm_didInit{modelp->m_didInit}
    // Setup top module instance
    , TOP{this, namep}
{
    // Check resources
    Verilated::stackCheck(92);
    // Setup sub module instances
    // Configure time unit / time precision
    _vm_contextp__->timeunit(-12);
    _vm_contextp__->timeprecision(-12);
    // Setup each module's pointers to their submodules
    // Setup each module's pointer back to symbol table (for public functions)
    TOP.__Vconfigure(true);
    // Setup scopes
    VerilatedScope::scopesConstructFromTable(Vtop__Syms__VpiScopeTable, 4, this);
    // Set up scope hierarchy
    __Vhier.add(0, __Vscopep_fixed_pt_add);
    __Vhier.add(__Vscopep_fixed_pt_add, __Vscopep_fixed_pt_add__sum_resize);
    __Vhier.add(__Vscopep_fixed_pt_add__sum_resize, __Vscopep_fixed_pt_add__sum_resize__g_overflow_check);
    // Setup export functions - final: 0
    // Setup export functions - final: 1
    // Setup public variables
    __Vscopep_TOP->varsInsertFromTable(Vtop___024root__VpiVarTable0, 4, &(TOP));
    __Vscopep_fixed_pt_add->varsInsertFromTable(Vtop___024root__VpiVarTable1, 7, &(TOP));
    __Vscopep_fixed_pt_add->varInsert("FRAC_WIDTH_SUM", const_cast<void*>(static_cast<const void*>(&(TOP.fixed_pt_add__DOT__FRAC_WIDTH_SUM))), true, VLVT_UINT32, VLVD_NODIR|VLVF_PUB_RW|VLVF_DPI_CLAY|VLVF_SIGNED, 0, 1 ,31,0);
    __Vscopep_fixed_pt_add->varInsert("FRAC_WIDTH_X", const_cast<void*>(static_cast<const void*>(&(TOP.fixed_pt_add__DOT__FRAC_WIDTH_X))), true, VLVT_UINT32, VLVD_NODIR|VLVF_PUB_RW|VLVF_DPI_CLAY|VLVF_SIGNED, 0, 1 ,31,0);
    __Vscopep_fixed_pt_add->varInsert("FRAC_WIDTH_Y", const_cast<void*>(static_cast<const void*>(&(TOP.fixed_pt_add__DOT__FRAC_WIDTH_Y))), true, VLVT_UINT32, VLVD_NODIR|VLVF_PUB_RW|VLVF_DPI_CLAY|VLVF_SIGNED, 0, 1 ,31,0);
    __Vscopep_fixed_pt_add->varInsert("FRAC_WIDTH_Z", const_cast<void*>(static_cast<const void*>(&(TOP.fixed_pt_add__DOT__FRAC_WIDTH_Z))), true, VLVT_UINT32, VLVD_NODIR|VLVF_PUB_RW|VLVF_DPI_CLAY|VLVF_SIGNED, 0, 1 ,31,0);
    __Vscopep_fixed_pt_add->varInsert("INT_WIDTH_SUM", const_cast<void*>(static_cast<const void*>(&(TOP.fixed_pt_add__DOT__INT_WIDTH_SUM))), true, VLVT_UINT32, VLVD_NODIR|VLVF_PUB_RW|VLVF_DPI_CLAY|VLVF_SIGNED, 0, 1 ,31,0);
    __Vscopep_fixed_pt_add->varInsert("INT_WIDTH_X", const_cast<void*>(static_cast<const void*>(&(TOP.fixed_pt_add__DOT__INT_WIDTH_X))), true, VLVT_UINT32, VLVD_NODIR|VLVF_PUB_RW|VLVF_DPI_CLAY|VLVF_SIGNED, 0, 1 ,31,0);
    __Vscopep_fixed_pt_add->varInsert("INT_WIDTH_Y", const_cast<void*>(static_cast<const void*>(&(TOP.fixed_pt_add__DOT__INT_WIDTH_Y))), true, VLVT_UINT32, VLVD_NODIR|VLVF_PUB_RW|VLVF_DPI_CLAY|VLVF_SIGNED, 0, 1 ,31,0);
    __Vscopep_fixed_pt_add->varInsert("SUBTRACT", const_cast<void*>(static_cast<const void*>(&(TOP.fixed_pt_add__DOT__SUBTRACT))), true, VLVT_UINT8, VLVD_NODIR|VLVF_PUB_RW|VLVF_DPI_CLAY|VLVF_BITVAR, 0, 0);
    __Vscopep_fixed_pt_add->varInsert("WIDTH_SUM", const_cast<void*>(static_cast<const void*>(&(TOP.fixed_pt_add__DOT__WIDTH_SUM))), true, VLVT_UINT32, VLVD_NODIR|VLVF_PUB_RW|VLVF_DPI_CLAY|VLVF_SIGNED, 0, 1 ,31,0);
    __Vscopep_fixed_pt_add->varInsert("WIDTH_X", const_cast<void*>(static_cast<const void*>(&(TOP.fixed_pt_add__DOT__WIDTH_X))), true, VLVT_UINT32, VLVD_NODIR|VLVF_PUB_RW|VLVF_DPI_CLAY|VLVF_SIGNED, 0, 1 ,31,0);
    __Vscopep_fixed_pt_add->varInsert("WIDTH_Y", const_cast<void*>(static_cast<const void*>(&(TOP.fixed_pt_add__DOT__WIDTH_Y))), true, VLVT_UINT32, VLVD_NODIR|VLVF_PUB_RW|VLVF_DPI_CLAY|VLVF_SIGNED, 0, 1 ,31,0);
    __Vscopep_fixed_pt_add->varInsert("WIDTH_Z", const_cast<void*>(static_cast<const void*>(&(TOP.fixed_pt_add__DOT__WIDTH_Z))), true, VLVT_UINT32, VLVD_NODIR|VLVF_PUB_RW|VLVF_DPI_CLAY|VLVF_SIGNED, 0, 1 ,31,0);
    __Vscopep_fixed_pt_add__sum_resize->varsInsertFromTable(Vtop___024root__VpiVarTable2, 4, &(TOP));
    __Vscopep_fixed_pt_add__sum_resize->varInsert("FRAC_WIDTH_X", const_cast<void*>(static_cast<const void*>(&(TOP.fixed_pt_add__DOT__sum_resize__DOT__FRAC_WIDTH_X))), true, VLVT_UINT32, VLVD_NODIR|VLVF_PUB_RW|VLVF_DPI_CLAY|VLVF_SIGNED, 0, 1 ,31,0);
    __Vscopep_fixed_pt_add__sum_resize->varInsert("FRAC_WIDTH_Z", const_cast<void*>(static_cast<const void*>(&(TOP.fixed_pt_add__DOT__sum_resize__DOT__FRAC_WIDTH_Z))), true, VLVT_UINT32, VLVD_NODIR|VLVF_PUB_RW|VLVF_DPI_CLAY|VLVF_SIGNED, 0, 1 ,31,0);
    __Vscopep_fixed_pt_add__sum_resize->varInsert("INT_WIDTH_X", const_cast<void*>(static_cast<const void*>(&(TOP.fixed_pt_add__DOT__sum_resize__DOT__INT_WIDTH_X))), true, VLVT_UINT32, VLVD_NODIR|VLVF_PUB_RW|VLVF_DPI_CLAY|VLVF_SIGNED, 0, 1 ,31,0);
    __Vscopep_fixed_pt_add__sum_resize->varInsert("INT_WIDTH_Z", const_cast<void*>(static_cast<const void*>(&(TOP.fixed_pt_add__DOT__sum_resize__DOT__INT_WIDTH_Z))), true, VLVT_UINT32, VLVD_NODIR|VLVF_PUB_RW|VLVF_DPI_CLAY|VLVF_SIGNED, 0, 1 ,31,0);
    __Vscopep_fixed_pt_add__sum_resize->varInsert("SHIFT", const_cast<void*>(static_cast<const void*>(&(TOP.fixed_pt_add__DOT__sum_resize__DOT__SHIFT))), true, VLVT_UINT32, VLVD_NODIR|VLVF_PUB_RW|VLVF_DPI_CLAY|VLVF_SIGNED, 0, 1 ,31,0);
    __Vscopep_fixed_pt_add__sum_resize->varInsert("WIDTH_T", const_cast<void*>(static_cast<const void*>(&(TOP.fixed_pt_add__DOT__sum_resize__DOT__WIDTH_T))), true, VLVT_UINT32, VLVD_NODIR|VLVF_PUB_RW|VLVF_DPI_CLAY|VLVF_SIGNED, 0, 1 ,31,0);
    __Vscopep_fixed_pt_add__sum_resize->varInsert("WIDTH_X", const_cast<void*>(static_cast<const void*>(&(TOP.fixed_pt_add__DOT__sum_resize__DOT__WIDTH_X))), true, VLVT_UINT32, VLVD_NODIR|VLVF_PUB_RW|VLVF_DPI_CLAY|VLVF_SIGNED, 0, 1 ,31,0);
    __Vscopep_fixed_pt_add__sum_resize->varInsert("WIDTH_Z", const_cast<void*>(static_cast<const void*>(&(TOP.fixed_pt_add__DOT__sum_resize__DOT__WIDTH_Z))), true, VLVT_UINT32, VLVD_NODIR|VLVF_PUB_RW|VLVF_DPI_CLAY|VLVF_SIGNED, 0, 1 ,31,0);
    __Vscopep_fixed_pt_add__sum_resize__g_overflow_check->varsInsertFromTable(Vtop___024root__VpiVarTable3, 1, &(TOP));
}

Vtop__Syms::~Vtop__Syms() {
    // Tear down scope hierarchy
    __Vhier.remove(0, __Vscopep_fixed_pt_add);
    __Vhier.remove(__Vscopep_fixed_pt_add, __Vscopep_fixed_pt_add__sum_resize);
    __Vhier.remove(__Vscopep_fixed_pt_add__sum_resize, __Vscopep_fixed_pt_add__sum_resize__g_overflow_check);
    // Clear keys from hierarchy map after values have been removed
    __Vhier.clear();
    // Tear down scopes
    VL_DO_CLEAR(delete __Vscopep_TOP, __Vscopep_TOP = nullptr);
    VL_DO_CLEAR(delete __Vscopep_fixed_pt_add, __Vscopep_fixed_pt_add = nullptr);
    VL_DO_CLEAR(delete __Vscopep_fixed_pt_add__sum_resize, __Vscopep_fixed_pt_add__sum_resize = nullptr);
    VL_DO_CLEAR(delete __Vscopep_fixed_pt_add__sum_resize__g_overflow_check, __Vscopep_fixed_pt_add__sum_resize__g_overflow_check = nullptr);
    // Tear down sub module instances
}
