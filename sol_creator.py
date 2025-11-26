def create_sol(mdl,nuse_vars,v_buy_var,v_sell_var,dc_vars,v_use_var,vehicle_distribution_keys,v_buy_keys,v_sell_keys,distance_covered_keys,v_use_keys,z_carbon,z_carbon_keys,dp_vars,dp_keys):
    sol_nuse=[]
    sol_v_buy=[]
    sol_v_sell=[]
    sol_dc= []
    sol_v_use=[]
    sol_z_carbon = []
    sol_dp = []


    for key in vehicle_distribution_keys:
        sol_nuse.append(nuse_vars[key])
    for key in v_buy_keys:
        sol_v_buy.append(v_buy_var[key])
    for key in v_sell_keys:
        sol_v_sell.append(v_sell_var[key])
    for key in distance_covered_keys:
        sol_dc.append(dc_vars[key])
    for key in v_use_keys:
        sol_v_use.append(v_use_var[key])
    for key in z_carbon_keys:
        sol_z_carbon.append(z_carbon[key])
    for key in dp_keys:
        sol_dp.append(dp_vars[key])


    v_buy_sols=list(mdl.solution.get_values(sol_v_buy))
    v_sell_sols=list(mdl.solution.get_values(sol_v_sell))
    nuse_sols=list(mdl.solution.get_values(sol_nuse))
    dc_sols=list(mdl.solution.get_values(sol_dc))
    v_use_sols=list(mdl.solution.get_values(sol_v_use))
    z_carbon_sols = list(mdl.solution.get_values(sol_z_carbon))
    dp_sols = list(mdl.solution.get_values(sol_dp))


    nuse_sols_dict={}
    v_buy_sols_dict={}
    v_sell_sols_dict={}
    dc_sols_dict={}
    v_use_sols_dict={}
    z_carbon_sols_dict={}
    dp_sols_dict = {}

    for i in range(len(v_buy_keys)):
        v_buy_sols_dict[v_buy_keys[i]] = v_buy_sols[i]
    for i in range(len(v_sell_keys)):
        v_sell_sols_dict[v_sell_keys[i]] = v_sell_sols[i]
    for i in range(len(vehicle_distribution_keys)):
        nuse_sols_dict[vehicle_distribution_keys[i]]=nuse_sols[i]
    for i in range(len(distance_covered_keys)):
        dc_sols_dict[distance_covered_keys[i]] = dc_sols[i]
    for i in range(len(v_use_keys)):
        v_use_sols_dict[v_use_keys[i]] = v_use_sols[i]
    for i in range(len(z_carbon_keys)):
        z_carbon_sols_dict[z_carbon_keys[i]] = z_carbon_sols[i]
    for i in range(len(dp_keys)):
        dp_sols_dict[dp_keys[i]] = dp_sols[i]
    
    save_sol={"BUY":v_buy_sols_dict,"SELL":v_sell_sols_dict,"USE":v_use_sols_dict,"NUSE":nuse_sols_dict,"DC":dc_sols_dict, "ZC":z_carbon_sols_dict, "DP":dp_sols_dict}
    return save_sol