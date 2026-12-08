// Verilated -*- C++ -*-
// DESCRIPTION: Verilator output: Symbol table implementation internals

#include "Vtop__pch.h"
#include "Vtop.h"
#include "Vtop___024root.h"

// FUNCTIONS
Vtop__Syms::~Vtop__Syms()
{

    // Tear down scope hierarchy
    __Vhier.remove(0, &__Vscope_pid_controller);

}

Vtop__Syms::Vtop__Syms(VerilatedContext* contextp, const char* namep, Vtop* modelp)
    : VerilatedSyms{contextp}
    // Setup internal state of the Syms class
    , __Vm_modelp{modelp}
    // Setup module instances
    , TOP{this, namep}
{
    // Configure time unit / time precision
    _vm_contextp__->timeunit(-12);
    _vm_contextp__->timeprecision(-12);
    // Setup each module's pointers to their submodules
    // Setup each module's pointer back to symbol table (for public functions)
    TOP.__Vconfigure(true);
    // Setup scopes
    __Vscope_TOP.configure(this, name(), "TOP", "TOP", 0, VerilatedScope::SCOPE_OTHER);
    __Vscope_pid_controller.configure(this, name(), "pid_controller", "pid_controller", -12, VerilatedScope::SCOPE_MODULE);

    // Set up scope hierarchy
    __Vhier.add(0, &__Vscope_pid_controller);

    // Setup export functions
    for (int __Vfinal = 0; __Vfinal < 2; ++__Vfinal) {
        __Vscope_TOP.varInsert(__Vfinal,"Kd", &(TOP.Kd), false, VLVT_UINT16,VLVD_IN|VLVF_PUB_RW,1 ,15,0);
        __Vscope_TOP.varInsert(__Vfinal,"Ki", &(TOP.Ki), false, VLVT_UINT16,VLVD_IN|VLVF_PUB_RW,1 ,15,0);
        __Vscope_TOP.varInsert(__Vfinal,"Kp", &(TOP.Kp), false, VLVT_UINT16,VLVD_IN|VLVF_PUB_RW,1 ,15,0);
        __Vscope_TOP.varInsert(__Vfinal,"busy", &(TOP.busy), false, VLVT_UINT8,VLVD_OUT|VLVF_PUB_RW,0);
        __Vscope_TOP.varInsert(__Vfinal,"clk", &(TOP.clk), false, VLVT_UINT8,VLVD_IN|VLVF_PUB_RW,0);
        __Vscope_TOP.varInsert(__Vfinal,"data_valid_in", &(TOP.data_valid_in), false, VLVT_UINT8,VLVD_IN|VLVF_PUB_RW,0);
        __Vscope_TOP.varInsert(__Vfinal,"data_valid_out", &(TOP.data_valid_out), false, VLVT_UINT8,VLVD_OUT|VLVF_PUB_RW,0);
        __Vscope_TOP.varInsert(__Vfinal,"des_state", &(TOP.des_state), false, VLVT_UINT16,VLVD_IN|VLVF_PUB_RW,1 ,11,0);
        __Vscope_TOP.varInsert(__Vfinal,"inp_state", &(TOP.inp_state), false, VLVT_UINT16,VLVD_IN|VLVF_PUB_RW,1 ,11,0);
        __Vscope_TOP.varInsert(__Vfinal,"out_cmd", &(TOP.out_cmd), false, VLVT_UINT16,VLVD_OUT|VLVF_PUB_RW,1 ,11,0);
        __Vscope_TOP.varInsert(__Vfinal,"rst", &(TOP.rst), false, VLVT_UINT8,VLVD_IN|VLVF_PUB_RW,0);
        __Vscope_TOP.varInsert(__Vfinal,"sat_hi", &(TOP.sat_hi), false, VLVT_UINT8,VLVD_OUT|VLVF_PUB_RW,0);
        __Vscope_TOP.varInsert(__Vfinal,"sat_lo", &(TOP.sat_lo), false, VLVT_UINT8,VLVD_OUT|VLVF_PUB_RW,0);
        __Vscope_pid_controller.varInsert(__Vfinal,"ALPHA_DIV_FACTOR", const_cast<void*>(static_cast<const void*>(&(TOP.pid_controller__DOT__ALPHA_DIV_FACTOR))), true, VLVT_UINT32,VLVD_NODIR|VLVF_PUB_RW,1 ,31,0);
        __Vscope_pid_controller.varInsert(__Vfinal,"DERIV_FRAC_BITS", const_cast<void*>(static_cast<const void*>(&(TOP.pid_controller__DOT__DERIV_FRAC_BITS))), true, VLVT_UINT32,VLVD_NODIR|VLVF_PUB_RW,1 ,31,0);
        __Vscope_pid_controller.varInsert(__Vfinal,"FRAC_WIDTH", const_cast<void*>(static_cast<const void*>(&(TOP.pid_controller__DOT__FRAC_WIDTH))), true, VLVT_UINT32,VLVD_NODIR|VLVF_PUB_RW,1 ,31,0);
        __Vscope_pid_controller.varInsert(__Vfinal,"GAIN_DATA_WIDTH", const_cast<void*>(static_cast<const void*>(&(TOP.pid_controller__DOT__GAIN_DATA_WIDTH))), true, VLVT_UINT32,VLVD_NODIR|VLVF_PUB_RW,1 ,31,0);
        __Vscope_pid_controller.varInsert(__Vfinal,"I_MAX", const_cast<void*>(static_cast<const void*>(&(TOP.pid_controller__DOT__I_MAX))), true, VLVT_UINT32,VLVD_NODIR|VLVF_PUB_RW,1 ,28,0);
        __Vscope_pid_controller.varInsert(__Vfinal,"I_MIN", const_cast<void*>(static_cast<const void*>(&(TOP.pid_controller__DOT__I_MIN))), true, VLVT_UINT32,VLVD_NODIR|VLVF_PUB_RW,1 ,28,0);
        __Vscope_pid_controller.varInsert(__Vfinal,"Kd", &(TOP.pid_controller__DOT__Kd), false, VLVT_UINT16,VLVD_NODIR|VLVF_PUB_RW,1 ,15,0);
        __Vscope_pid_controller.varInsert(__Vfinal,"Ki", &(TOP.pid_controller__DOT__Ki), false, VLVT_UINT16,VLVD_NODIR|VLVF_PUB_RW,1 ,15,0);
        __Vscope_pid_controller.varInsert(__Vfinal,"Kp", &(TOP.pid_controller__DOT__Kp), false, VLVT_UINT16,VLVD_NODIR|VLVF_PUB_RW,1 ,15,0);
        __Vscope_pid_controller.varInsert(__Vfinal,"OUT_MAX", const_cast<void*>(static_cast<const void*>(&(TOP.pid_controller__DOT__OUT_MAX))), true, VLVT_UINT16,VLVD_NODIR|VLVF_PUB_RW,1 ,11,0);
        __Vscope_pid_controller.varInsert(__Vfinal,"OUT_MIN", const_cast<void*>(static_cast<const void*>(&(TOP.pid_controller__DOT__OUT_MIN))), true, VLVT_UINT16,VLVD_NODIR|VLVF_PUB_RW,1 ,11,0);
        __Vscope_pid_controller.varInsert(__Vfinal,"PROD_WIDTH", const_cast<void*>(static_cast<const void*>(&(TOP.pid_controller__DOT__PROD_WIDTH))), true, VLVT_UINT32,VLVD_NODIR|VLVF_PUB_RW|VLVF_DPI_CLAY,1 ,31,0);
        __Vscope_pid_controller.varInsert(__Vfinal,"SIG_DATA_WIDTH", const_cast<void*>(static_cast<const void*>(&(TOP.pid_controller__DOT__SIG_DATA_WIDTH))), true, VLVT_UINT32,VLVD_NODIR|VLVF_PUB_RW,1 ,31,0);
        __Vscope_pid_controller.varInsert(__Vfinal,"accept_data", &(TOP.pid_controller__DOT__accept_data), false, VLVT_UINT8,VLVD_NODIR|VLVF_PUB_RW,0);
        __Vscope_pid_controller.varInsert(__Vfinal,"busy", &(TOP.pid_controller__DOT__busy), false, VLVT_UINT8,VLVD_NODIR|VLVF_PUB_RW,0);
        __Vscope_pid_controller.varInsert(__Vfinal,"clk", &(TOP.pid_controller__DOT__clk), false, VLVT_UINT8,VLVD_NODIR|VLVF_PUB_RW,0);
        __Vscope_pid_controller.varInsert(__Vfinal,"d_prod", &(TOP.pid_controller__DOT__d_prod), false, VLVT_UINT32,VLVD_NODIR|VLVF_PUB_RW,1 ,28,0);
        __Vscope_pid_controller.varInsert(__Vfinal,"d_term", &(TOP.pid_controller__DOT__d_term), false, VLVT_UINT32,VLVD_NODIR|VLVF_PUB_RW,1 ,28,0);
        __Vscope_pid_controller.varInsert(__Vfinal,"d_wide_prod", &(TOP.pid_controller__DOT__d_wide_prod), false, VLVT_UINT64,VLVD_NODIR|VLVF_PUB_RW,1 ,33,0);
        __Vscope_pid_controller.varInsert(__Vfinal,"data_valid_in", &(TOP.pid_controller__DOT__data_valid_in), false, VLVT_UINT8,VLVD_NODIR|VLVF_PUB_RW,0);
        __Vscope_pid_controller.varInsert(__Vfinal,"data_valid_out", &(TOP.pid_controller__DOT__data_valid_out), false, VLVT_UINT8,VLVD_NODIR|VLVF_PUB_RW,0);
        __Vscope_pid_controller.varInsert(__Vfinal,"deriv_scaled", &(TOP.pid_controller__DOT__deriv_scaled), false, VLVT_UINT32,VLVD_NODIR|VLVF_PUB_RW,1 ,19,0);
        __Vscope_pid_controller.varInsert(__Vfinal,"deriv_vel", &(TOP.pid_controller__DOT__deriv_vel), false, VLVT_UINT32,VLVD_NODIR|VLVF_PUB_RW,1 ,18,0);
        __Vscope_pid_controller.varInsert(__Vfinal,"deriv_vel_filt", &(TOP.pid_controller__DOT__deriv_vel_filt), false, VLVT_UINT32,VLVD_NODIR|VLVF_PUB_RW,1 ,19,0);
        __Vscope_pid_controller.varInsert(__Vfinal,"deriv_vel_filt_d", &(TOP.pid_controller__DOT__deriv_vel_filt_d), false, VLVT_UINT32,VLVD_NODIR|VLVF_PUB_RW,1 ,19,0);
        __Vscope_pid_controller.varInsert(__Vfinal,"des_state", &(TOP.pid_controller__DOT__des_state), false, VLVT_UINT16,VLVD_NODIR|VLVF_PUB_RW,1 ,11,0);
        __Vscope_pid_controller.varInsert(__Vfinal,"i_bounded", &(TOP.pid_controller__DOT__i_bounded), false, VLVT_UINT32,VLVD_NODIR|VLVF_PUB_RW,1 ,28,0);
        __Vscope_pid_controller.varInsert(__Vfinal,"i_clamp", &(TOP.pid_controller__DOT__i_clamp), false, VLVT_UINT8,VLVD_NODIR|VLVF_PUB_RW,0);
        __Vscope_pid_controller.varInsert(__Vfinal,"i_current", &(TOP.pid_controller__DOT__i_current), false, VLVT_UINT32,VLVD_NODIR|VLVF_PUB_RW,1 ,28,0);
        __Vscope_pid_controller.varInsert(__Vfinal,"i_next", &(TOP.pid_controller__DOT__i_next), false, VLVT_UINT32,VLVD_NODIR|VLVF_PUB_RW,1 ,29,0);
        __Vscope_pid_controller.varInsert(__Vfinal,"i_prod", &(TOP.pid_controller__DOT__i_prod), false, VLVT_UINT32,VLVD_NODIR|VLVF_PUB_RW,1 ,28,0);
        __Vscope_pid_controller.varInsert(__Vfinal,"inp_state", &(TOP.pid_controller__DOT__inp_state), false, VLVT_UINT16,VLVD_NODIR|VLVF_PUB_RW,1 ,11,0);
        __Vscope_pid_controller.varInsert(__Vfinal,"non_pos_i_prod", &(TOP.pid_controller__DOT__non_pos_i_prod), false, VLVT_UINT8,VLVD_NODIR|VLVF_PUB_RW,0);
        __Vscope_pid_controller.varInsert(__Vfinal,"out_cmd", &(TOP.pid_controller__DOT__out_cmd), false, VLVT_UINT16,VLVD_NODIR|VLVF_PUB_RW,1 ,11,0);
        __Vscope_pid_controller.varInsert(__Vfinal,"p_prod", &(TOP.pid_controller__DOT__p_prod), false, VLVT_UINT32,VLVD_NODIR|VLVF_PUB_RW,1 ,28,0);
        __Vscope_pid_controller.varInsert(__Vfinal,"p_term", &(TOP.pid_controller__DOT__p_term), false, VLVT_UINT32,VLVD_NODIR|VLVF_PUB_RW,1 ,28,0);
        __Vscope_pid_controller.varInsert(__Vfinal,"pid_sum", &(TOP.pid_controller__DOT__pid_sum), false, VLVT_UINT32,VLVD_NODIR|VLVF_PUB_RW,1 ,31,0);
        __Vscope_pid_controller.varInsert(__Vfinal,"rst", &(TOP.pid_controller__DOT__rst), false, VLVT_UINT8,VLVD_NODIR|VLVF_PUB_RW,0);
        __Vscope_pid_controller.varInsert(__Vfinal,"sat_hi", &(TOP.pid_controller__DOT__sat_hi), false, VLVT_UINT8,VLVD_NODIR|VLVF_PUB_RW,0);
        __Vscope_pid_controller.varInsert(__Vfinal,"sat_hi_current", &(TOP.pid_controller__DOT__sat_hi_current), false, VLVT_UINT8,VLVD_NODIR|VLVF_PUB_RW,0);
        __Vscope_pid_controller.varInsert(__Vfinal,"sat_lo", &(TOP.pid_controller__DOT__sat_lo), false, VLVT_UINT8,VLVD_NODIR|VLVF_PUB_RW,0);
        __Vscope_pid_controller.varInsert(__Vfinal,"sat_lo_current", &(TOP.pid_controller__DOT__sat_lo_current), false, VLVT_UINT8,VLVD_NODIR|VLVF_PUB_RW,0);
        __Vscope_pid_controller.varInsert(__Vfinal,"unbounded_pid_sum", &(TOP.pid_controller__DOT__unbounded_pid_sum), false, VLVT_UINT32,VLVD_NODIR|VLVF_PUB_RW,1 ,31,0);
        __Vscope_pid_controller.varInsert(__Vfinal,"update_out", &(TOP.pid_controller__DOT__update_out), false, VLVT_UINT8,VLVD_NODIR|VLVF_PUB_RW,0);
        __Vscope_pid_controller.varInsert(__Vfinal,"vel", &(TOP.pid_controller__DOT__vel), false, VLVT_UINT16,VLVD_NODIR|VLVF_PUB_RW,1 ,12,0);
        __Vscope_pid_controller.varInsert(__Vfinal,"vel_d", &(TOP.pid_controller__DOT__vel_d), false, VLVT_UINT16,VLVD_NODIR|VLVF_PUB_RW,1 ,12,0);
    }
}
