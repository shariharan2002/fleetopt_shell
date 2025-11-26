
class vehicle_info:
        def __init__(self,vehicle_info_list):
            self.sb=vehicle_info_list[0]
            self.db=vehicle_info_list[1]
            self.type=vehicle_info_list[2]
            self.purchase_year=vehicle_info_list[3]
            self.purchase_cost=vehicle_info_list[4]
            self.range=vehicle_info_list[5]
            self.use_set=[]
            self.sale_set=[]
            self.buy_key=[]
            self.sell_keys=[]
            self.use_keys=[]
            self.fuel_types = []
            
def mdl_vars_retriever(vehicles_dict, lower_year, upper_year, json_params_obj, combinations_yr_s_d, vehicles_fuels_dict, no_of_scenarios):

    vehicle_info_dict={}
    for vehicle_id,vehicle_info_list in vehicles_dict.items():
        obj=vehicle_info(vehicle_info_list)
        vehicle_info_dict[(obj.type,obj.sb,obj.purchase_year)] = obj



    bev_max_sale_year = json_params_obj.json_bev_max_sale_year
    lng_max_sale_year = json_params_obj.json_lng_max_sale_year
    diesel_max_sale_year = json_params_obj.json_diesel_max_sale_year

    max_sale_year_dict={}
    for year in range(lower_year,upper_year):
        max_sale_year_dict[("BEV",year)] = bev_max_sale_year
        max_sale_year_dict[("LNG",year)] = lng_max_sale_year
        max_sale_year_dict[("Diesel",year)] = diesel_max_sale_year
    
    if json_params_obj.json_bev_retirement==True:
        temp_dict={2023:3,2024:3,2025:4,2026:4,2027:5,2028:5,2029:6,2030:6,2031:7,2032:8,2033:9,2034:10,2035:10,2036:10,2037:10,2038:10}
        for year in range(lower_year,upper_year):
            max_sale_year_dict[("BEV",year)] = temp_dict[year]

    v_buy_keys=[]
    v_sell_keys=[]
    v_use_keys=[]

    for key in vehicle_info_dict.keys():
        temp_key=list(key)
        temp_key.append("Buy")
        v_buy_keys.append(tuple(temp_key))
        vehicle_info_dict[key].buy_key=tuple(temp_key)


    use_years_by_vehicle={}
    for model,model_class in vehicle_info_dict.items():
        use_years_by_vehicle[model]=[]
        model_type =model[0]
        model_purchase_year=model[2]
        max_sale_year = max_sale_year_dict[(model_type,model_purchase_year)]

        for use_year in range(model_class.purchase_year,model_class.purchase_year+max_sale_year):
            if use_year <=2038:
                use_years_by_vehicle[model].append((use_year))
        model_class.use_set=sorted(use_years_by_vehicle[model].copy())
        model_class.sale_set=sorted(use_years_by_vehicle[model].copy())

    buy_sell_linkers={}
    b_s={}
    for model,model_info in vehicle_info_dict.items():
        buy_sell_linkers[model]=[model_info.buy_key]
        b_s[model]=[]
    #     for sell_year in range(value[3],max(value[3]+max_sale_year,2038)):
        for sell_year in vehicle_info_dict[model].sale_set :

            sell_key=list(model)
            sell_key.append(sell_year)
            sell_key.append("Sell")
            sell_key=tuple(sell_key)

            v_sell_keys.append(sell_key)
            buy_sell_linkers[model].append(sell_key)
            b_s[model].append(sell_key)

            vehicle_info_dict[model].sell_keys.append(sell_key)
    
        for use_year in vehicle_info_dict[model].use_set :

            use_key=list(model)
            use_key.append(use_year)
            use_key.append("Use")
            use_key=tuple(use_key)
            v_use_keys.append(use_key)

            vehicle_info_dict[model].use_keys.append(use_key)
        


    new_vfd={}    
    for k,v in vehicles_fuels_dict.items():
        revised_k=(k.split("_")[0],k.split("_")[1],int(k.split("_")[2]))
        new_vfd[revised_k]=v
    vehicles_fuels_dict=new_vfd.copy()



    vehicle_fuel_combinations={}
    for model in vehicle_info_dict.keys():
        vehicle_fuel_combinations[model]=[]
    for model,fuel_types_list in vehicles_fuels_dict.items():
        for fuel_info in fuel_types_list:
            fuel_type = fuel_info[0]
            fuel_consumption = fuel_info[1]
            vehicle_fuel_combinations[model].append((model[0],model[1],model[2],fuel_type))
            vehicle_info_dict[model].fuel_types.append((fuel_type,fuel_consumption))


    feasible_vehicle_dict={}
    for k in combinations_yr_s_d:
        feasible_vehicle_dict[k]=[]

    for demand_sector,feasible_vehicle_list in feasible_vehicle_dict.items():
        year_under_consideration=demand_sector[0]
        size_under_consideration=demand_sector[1]
        distance_bucket_under_consideration=demand_sector[2]
        for model,model_class in vehicle_info_dict.items():
            if year_under_consideration in model_class.use_set and size_under_consideration==model_class.sb:
                if distance_bucket_under_consideration=='D1'   and model_class.db in ['D1','D2','D3','D4']:
                    feasible_vehicle_list.append(model)
                elif distance_bucket_under_consideration=='D2' and model_class.db in ['D2','D3','D4']:
                    feasible_vehicle_list.append(model)
                elif distance_bucket_under_consideration=='D3' and model_class.db in ['D3','D4']:
                    feasible_vehicle_list.append(model)
                elif distance_bucket_under_consideration=='D4' and model_class.db in ['D4']:
                    feasible_vehicle_list.append(model)
                    
    for demand_sector,models_list in feasible_vehicle_dict.items():
        temp_list=[]
        for model in models_list:
            for values in vehicle_fuel_combinations[model]:
                current_key=list(model)
                current_key.append(demand_sector[0])
                current_key.append(values[-1])
                current_key.append(demand_sector[-1])
                current_key=tuple(current_key)
                temp_list.append(current_key)
        feasible_vehicle_dict[demand_sector]=temp_list
        

    consumption_dict={}
    for model,fuel_types_list in vehicles_fuels_dict.items():
        for fuel_info in fuel_types_list:
            model_fuel_key=list(model)
            fuel_type = fuel_info[0]
            fuel_consumption = fuel_info[1]
            model_fuel_key.append(fuel_type)
            model_fuel_key=tuple(model_fuel_key)

            consumption_dict[model_fuel_key]=fuel_consumption


    distance_covered_keys=[]
    vehicle_distribution_keys=[]

    use_DC_mapper={}
    use_nuse_mapper={}
    for k in v_use_keys:
        use_DC_mapper[k]=[]
        use_nuse_mapper[k]=[]

    for use_variable in v_use_keys:
        use_model=(use_variable[0],use_variable[1],use_variable[2])
        use_year=use_variable[3]
        for fuel_combination in vehicle_fuel_combinations[use_model]:
            model_useyear_fuel_key= list(use_variable)
            model_useyear_fuel_key.pop()
            model_useyear_fuel_key.append(fuel_combination[-1])
            max_dx_bucket=int(vehicle_info_dict[model].db[-1])
            for dx_bucket in range(1,max_dx_bucket+1):
                temp_key=model_useyear_fuel_key.copy()
                temp_key.append("D"+str(dx_bucket))
                temp_key1=temp_key.copy()

                temp_key.append("DC")
                temp_key=tuple(temp_key)
                distance_covered_keys.append(temp_key)

                temp_key1.append("NUSE")
                temp_key1=tuple(temp_key1)
                vehicle_distribution_keys.append(temp_key1)

                use_DC_mapper[use_variable].append(temp_key)
                use_nuse_mapper[use_variable].append(temp_key1)
    return vehicle_info_dict, v_buy_keys, v_sell_keys, v_use_keys, use_years_by_vehicle, buy_sell_linkers, b_s,  vehicle_fuel_combinations, feasible_vehicle_dict, consumption_dict, distance_covered_keys, vehicle_distribution_keys, use_nuse_mapper, use_DC_mapper
