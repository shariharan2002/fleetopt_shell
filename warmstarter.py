
#WARMSTART
def warm_starter_cplex(mdl,data, v_buy_var, v_sell_var, v_use_var, nuse_vars, dc_vars, z_carbon, dp_vars):
    warmstart = mdl.new_solution()


    buy_warm_sol=data["BUY"]
    sell_warm_sol=data["SELL"]
    use_warm_sol=data["USE"]
    nuse_warm_sol=data["NUSE"]
    dc_warm_sol=data["DC"]
    zc_warm_sol = data["ZC"]
    dp_warm_sol = data["DP"]

    for k,v in buy_warm_sol.items():
        warmstart.add_var_value(v_buy_var[k],v)
    for k,v in sell_warm_sol.items():
        warmstart.add_var_value(v_sell_var[k],v)
    for k,v in use_warm_sol.items():
        warmstart.add_var_value(v_use_var[k],v)
    for k,v in nuse_warm_sol.items():
        warmstart.add_var_value(nuse_vars[k],v)
    for k,v in dc_warm_sol.items():
        warmstart.add_var_value(dc_vars[k],v)
    for k,v in zc_warm_sol.items():
        warmstart.add_var_value(z_carbon[k],v)
    for k,v in dp_warm_sol.items():
        warmstart.add_var_value(dp_vars[k],v)
    
    print("adding warmstart")
    mdl.add_mip_start(warmstart)
    print("warmstart added")