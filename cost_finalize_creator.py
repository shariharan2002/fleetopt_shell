def cost_modifier(distance_costs_dict,buy_costs_dict,sell_revenue_dict,maintenance_insurance_cost_dict,maintenance_bevrsb_cost_dict, excess_carbon_dict, BEV_distance_dict, z_carbon_cost_dict, demand_penalty_costs_dict, CELimits_dict, other_params_obj, save_sol):
    for k,v in distance_costs_dict.items():
        distance_costs_dict[k] = v * save_sol["DC"][k]
    for k,v in buy_costs_dict.items():
        buy_costs_dict[k] = v * save_sol["BUY"][k]
    for k,v in sell_revenue_dict.items():
        sell_revenue_dict[k] = v*save_sol["SELL"][k]
    for k,v in maintenance_insurance_cost_dict.items():
        maintenance_insurance_cost_dict[k] = v * save_sol["USE"][k]
    for k,v in z_carbon_cost_dict.items():
        z_carbon_cost_dict[k] = v*save_sol["ZC"][k]
    for k,v in demand_penalty_costs_dict.items():
        demand_penalty_costs_dict[k] = v*save_sol["DP"][k]
    
    maintenance_bevrsb_cost_dict_val ={}
    for k in maintenance_bevrsb_cost_dict.keys():
        maintenance_bevrsb_cost_dict_val[k] = 0
    for k,v in maintenance_bevrsb_cost_dict.items():
         for item in v:
             coeff = item[0]
             key = item[1]
             maintenance_bevrsb_cost_dict_val[k] += coeff * save_sol["NUSE"][key]
    
    
    excess_carbon_dict_val ={}
    for k in excess_carbon_dict.keys():
        excess_carbon_dict_val[k] = 0
    for k,v in excess_carbon_dict.items():
        for item in v[0]:
            key = item[0]
            val = item[1]
            eps = item[2]
            excess_carbon_dict_val[k] += (save_sol["DC"][key] * val)  + eps

    # print(excess_carbon_dict_val,CELimits_dict)
    for k,v in excess_carbon_dict_val.items():
        excess_carbon_dict_val[k] -= CELimits_dict[k] 

        excess_carbon_dict_val[k] *= (other_params_obj.year_wise_carbon_penalty_percent[k]/100)*other_params_obj.carbon_emission_penalty
    # print(excess_carbon_dict_val)


    BEV_distance_dict_val = {}
    for year in range(other_params_obj.lower_year, other_params_obj.upper_year):
        for sb in other_params_obj.sb_list:
            for db in other_params_obj.db_list:
                BEV_distance_dict_val[(year,sb,db)] = 0
    

    for k,v in BEV_distance_dict.items():
        keys_list = v[0]
        coeff = v[1]
        for key in keys_list:
            BEV_distance_dict_val[k] += save_sol["DC"][key] * coeff

    return distance_costs_dict,buy_costs_dict,sell_revenue_dict,maintenance_insurance_cost_dict, maintenance_bevrsb_cost_dict_val, excess_carbon_dict_val, BEV_distance_dict_val, z_carbon_cost_dict, demand_penalty_costs_dict