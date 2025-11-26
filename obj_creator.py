from distribution_creator import *
def obj_retriever(dc_vars, v_buy_var,  v_sell_var, v_use_var, nuse_vars, z_carbon, dp_vars, other_params_obj, mdl_var_params_obj, json_params_obj):
    distance_covered_keys = mdl_var_params_obj.distance_covered_keys
    v_buy_keys = mdl_var_params_obj.v_buy_keys
    vehicle_info_dict = mdl_var_params_obj.vehicle_info_dict
    v_sell_keys = mdl_var_params_obj.v_sell_keys
    resale_dict = mdl_var_params_obj.resale_dict
    v_use_keys = mdl_var_params_obj.v_use_keys
    maintenance_dict = mdl_var_params_obj.maintenance_dict
    insurance_dict =  mdl_var_params_obj.insurance_dict
    excess_carbon_dict =  mdl_var_params_obj.excess_carbon_dict
    vehicle_distribution_keys =  mdl_var_params_obj.vehicle_distribution_keys
    fuels_dict =  mdl_var_params_obj.fuels_dict
    consumption_dict =  mdl_var_params_obj.consumption_dict
    lower_year = mdl_var_params_obj.lower_year
    upper_year =  mdl_var_params_obj.upper_year
    demand_dict= mdl_var_params_obj.demand_dict
    dp_keys = mdl_var_params_obj.dp_keys



    
    distance_costs_dict = {}
    distance_costs=0


    if json_params_obj.json_cost_uncertainty == True:
        fuels_dict = generate_scenarios_fuel_cost(fuels_dict,json_params_obj)
    for key in distance_covered_keys:
        model     = (key[0],key[1],key[2])
        year_under= key[3]
        fuel_type = key[4]
        distance_costs_dict[key] =  fuels_dict[(year_under,fuel_type)][1] * consumption_dict[(model[0],model[1],model[2],fuel_type)]
        distance_costs += dc_vars[key] * fuels_dict[(year_under,fuel_type)][1] * consumption_dict[(model[0],model[1],model[2],fuel_type)]
        #distance_costs += distance_distribution_vars[key] * (fuels_dict[(year,fuel_type)][1]+((fuels_dict[(year,fuel_type)][2]/100)*fuels_dict[(year,fuel_type)][1])) * consumption_dict[(model,fuel_type)]
        #distance_costs += distance_distribution_vars[key] * (fuels_dict[(year,fuel_type)][1]-((fuels_dict[(year,fuel_type)][2]/100)*fuels_dict[(year,fuel_type)][1])) * consumption_dict[(model,fuel_type)]
    
    demand_penalty_coeff = 100
    demand_penalty_costs = 0
    demand_penalty_costs_dict = {}
    for key in dp_keys:
        demand_penalty_costs += dp_vars[key] * demand_penalty_coeff
        demand_penalty_costs_dict[key] = demand_penalty_coeff


    buy_costs=0
    buy_costs_dict = {}
    for key in v_buy_keys:
        model=(key[0],key[1],key[2])
        buy_costs_dict[key] = vehicle_info_dict[model].purchase_cost
        buy_costs += v_buy_var[key]*vehicle_info_dict[model].purchase_cost

    sell_revenue=0
    sell_revenue_dict = {}
    for key in v_sell_keys:
        model=(key[0],key[1],key[2])
        sell_year=key[3]
        purchase_year=key[2]
        sell_revenue_dict[key] = (resale_dict[sell_year-purchase_year+1]/100)*vehicle_info_dict[model].purchase_cost
        sell_revenue += v_sell_var[key]*(resale_dict[sell_year-purchase_year+1]/100)*vehicle_info_dict[model].purchase_cost
        if json_params_obj.json_bev_sale_cost_profile ==True:
            if model[0] =="BEV":
                sell_revenue += v_sell_var[key]*vehicle_info_dict[model].purchase_cost*(other_params_obj.bev_sale_cost_profile[sell_year]/100)


    maintenance_insurance_cost = 0
    maintenance_insurance_cost_dict = {}
    
    for key in v_use_keys:
        model=(key[0],key[1],key[2])
        use_year=key[3]
        purchase_year=key[2]
        no_of_years_in_use = use_year-purchase_year + 1
        mi_cost = vehicle_info_dict[model].purchase_cost*((maintenance_dict[no_of_years_in_use]/100) + (insurance_dict[no_of_years_in_use]/100))
        maintenance_insurance_cost_dict[key] = mi_cost
        maintenance_insurance_cost += mi_cost*v_use_var[key]


    maintenance_bevrsb_cost =0
    sb_list = ["S1","S2","S3","S4"]
    db_list = ["D1","D2","D3","D4"] 
    maintenance_bevrsb_cost_dict ={}
    for year in range(lower_year, upper_year):
        for sb in sb_list:
            for db in db_list:
                maintenance_bevrsb_cost_dict[(year,sb,db)] = []


#BEV RSB Costing
    if json_params_obj.json_rsb_breakdown==True:
        rsb_data = other_params_obj.rsb_map
    else:
        rsb_data = other_params_obj.rsb_map_default

    if json_params_obj.json_rsb_breakdown==True or json_params_obj.json_rsb_breakdown==False:
        for key in vehicle_distribution_keys:
            model=(key[0],key[1],key[2])
            sb = key[1]
            db = key[5]
            use_year = key[3]
            purchase_year = key[2]
            no_of_years_in_use = use_year-purchase_year + 1
            if model[0]=="BEV":
                extra_rsb_cost = vehicle_info_dict[model].purchase_cost*(maintenance_dict[no_of_years_in_use]/100) * rsb_data[(use_year,sb,db)]
                maintenance_bevrsb_cost_dict[(use_year,sb,db)].append((extra_rsb_cost, key))
                maintenance_bevrsb_cost += extra_rsb_cost * nuse_vars[key]

# BEV Reudndancy of Vehicles via Renting
    if json_params_obj.json_bev_redundancy == True:
        bev_redundancy_data = other_params_obj.bev_redundancy_data
    else:
        bev_redundancy_data = other_params_obj.bev_redundancy_data_default
    if json_params_obj.json_bev_redundancy == True or json_params_obj.json_bev_redundancy == False:
        BEV_distance = {}
        BEV_distance_dict ={}
        sb_list = ["S1","S2","S3","S4"]
        db_list = ["D1","D2","D3","D4"]

        for year in range(lower_year, upper_year):
            for sb in sb_list:
                for db in db_list:
                    BEV_distance[(year,sb,db)] = 0
                    BEV_distance_dict[(year,sb,db)] = [[], 0]

        for key in distance_covered_keys:   
            model     = (key[0],key[1],key[2])
            sb = key[1]
            db = key[5]
            year_under= key[3]
            fuel_type = key[4]
            dt = model[0]
            if dt =="BEV":
                BEV_distance_dict[(year_under,sb,db)][0].append(key)
                BEV_distance[(year_under,sb,db)] += dc_vars[key]
        
        BEV_final_cost = 0
        cheapest_veh_model_dict = mdl_var_params_obj.cheapest_veh_model_dict
        rental_cost_coeff = 0.20 #20% of purchase cost
        for k,v in BEV_distance.items():
            cheapest_veh_range = cheapest_veh_model_dict[k].range
            cheapest_veh_cost = cheapest_veh_model_dict[k].cost
            redundancy_insurance = (bev_redundancy_data[k]/100)

            no_of_vehicles = (redundancy_insurance*v)/cheapest_veh_range

            cost = no_of_vehicles * rental_cost_coeff * cheapest_veh_cost
            BEV_final_cost += cost
            BEV_distance_dict[k][1] = (redundancy_insurance/cheapest_veh_range)*rental_cost_coeff*cheapest_veh_cost



    z_carbon_cost = 0
    z_carbon_cost_dict = {}
    for k in excess_carbon_dict.keys():
        z_carbon_cost_dict[k] = 0
    for k,v in excess_carbon_dict.items():
         z_carbon_cost += z_carbon[k]*other_params_obj.year_wise_carbon_penalty_percent[k]*other_params_obj.carbon_emission_penalty
         z_carbon_cost_dict[k] = other_params_obj.year_wise_carbon_penalty_percent[k]*other_params_obj.carbon_emission_penalty
        #  carbon_penalty_cost += v[1]*other_params_obj.year_wise_carbon_penalty_percent[k]*other_params_obj.carbon_emission_penalty
        #  carbon_penalty_cost_dict[k] += v[1]*other_params_obj.year_wise_carbon_penalty_percent[k]*other_params_obj.carbon_emission_penalty
    
    return buy_costs, buy_costs_dict, sell_revenue, sell_revenue_dict, maintenance_insurance_cost, maintenance_insurance_cost_dict, maintenance_bevrsb_cost, maintenance_bevrsb_cost_dict,  distance_costs, distance_costs_dict, z_carbon_cost, z_carbon_cost_dict, BEV_final_cost, BEV_distance_dict, demand_penalty_costs, demand_penalty_costs_dict