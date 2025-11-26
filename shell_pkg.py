from data_paths import get_data
from mdl_vars_creator import mdl_vars_retriever
from sol_creator import create_sol
from obj_creator import obj_retriever
from helper_creator import *
from cost_finalize_creator import cost_modifier
from routes_creator import routes_creator_class
from routes_creator_json import routes_creator_json_class
from other_params_class_creator import other_params_class
from route_params_class_creator import route_params_class
from json_params_class_creator import json_params_class
from mdl_var_params_class_creator import mdl_var_params_class
from warmstarter import warm_starter_cplex
from distribution_creator import *


import csv
import itertools
import pickle
import timeit
import time

class file_params_class:
    def __init__(self, user_id, model_id):
        self.user_id = user_id
        self.model_id = model_id
        self.input_json_path = r'C:\Users\shari\OneDrive\Desktop\MISC UNCLASSIFIED DOCS\Shell Hackathon\Shell Development\Shell PKG\Input'
        self.output_json_path = r'C:\Users\shari\OneDrive\Desktop\MISC UNCLASSIFIED DOCS\Shell Hackathon\Shell Development\Shell PKG\Output'

class shell_class:
    def __init__(self,user_id,model_id):
        self.user_id = user_id
        self.model_id = model_id
    
    def shell_solve(self):
        file_params_obj = file_params_class(self.user_id, self.model_id)

        json_params_obj= json_params_class(file_params_obj)
        other_params_obj = other_params_class()

        CELimits_dict, maintenance_dict, insurance_dict, resale_dict, demand_dict, fuels_dict, vehicles_dict, vehicles_fuels_dict, combinations_yr_s_d = get_data(json_params_obj)
        
        no_of_scenarios = 1
        if json_params_obj.json_demand_uncertainty==True or json_params_obj.json_cost_uncertainty==True:
            no_of_scenarios=100
   

        #Ram Ram
        #Doing Model Formulation 3 specified in the PDF here. 

        lower_year=2023
        upper_year=2039

        vehicle_info_dict, v_buy_keys, v_sell_keys, v_use_keys, use_years_by_vehicle, buy_sell_linkers, b_s, vehicle_fuel_combinations, feasible_vehicle_dict, consumption_dict, distance_covered_keys, vehicle_distribution_keys, use_nuse_mapper, use_DC_mapper = mdl_vars_retriever(vehicles_dict, lower_year, upper_year, json_params_obj, combinations_yr_s_d, vehicles_fuels_dict, no_of_scenarios)

        

        from docplex.mp.model import Model
        mdl=Model("Shell_FleetTransitionChallenge")
        v_buy_var=mdl.integer_var_dict(v_buy_keys,lb=0,ub=150,name="Buy")
        v_sell_var=mdl.integer_var_dict(v_sell_keys,lb=0,name="Sell")
        v_use_var=mdl.integer_var_dict(v_use_keys,lb=0,name="Use")

        nuse_vars=mdl.integer_var_dict(vehicle_distribution_keys,lb=0,name="NUSE")
        dc_vars=mdl.continuous_var_dict(distance_covered_keys,lb=0,name="DC")
        print(len(v_buy_keys),len(v_sell_keys),len(v_use_keys), len(distance_covered_keys), len(vehicle_distribution_keys))
        # BUY USE SELL CONSTRAINT LINKER
        for model,model_sell_keys in b_s.items():
            for sell_index in range(len(model_sell_keys)):
                expression=0
                for buy_sell_key in buy_sell_linkers[model][0:sell_index+1]:
                    if buy_sell_key[-1]=="Buy":
                        expression+=v_buy_var[buy_sell_key]
                    elif buy_sell_key[-1]=="Sell":
                        expression-=v_sell_var[buy_sell_key]
                if(sell_index==len(model_sell_keys)-1):
                    mdl.add_constraint(v_sell_var[model_sell_keys[sell_index]]==expression)
                else:
                    mdl.add_constraint(v_sell_var[model_sell_keys[sell_index]]<=expression)
                    
                #Use Variable constraints linker
                usage_key = list(model_sell_keys[sell_index])
                usage_key.remove("Sell")
                usage_key.append("Use")
                usage_key=tuple(usage_key)
                
                mdl.add_constraint(v_use_var[usage_key]==expression)


        # DISTANCE COVERED LESS THAN RANGE
        for key in distance_covered_keys:
            base_key=[key[0],key[1],key[2],key[3],key[4],key[5]]

            model=(key[0],key[1],key[2])

            nuse_key= base_key.copy()
            nuse_key.append("NUSE")
            nuse_key=tuple(nuse_key)

            mdl.add_constraint(dc_vars[key] <= nuse_vars[nuse_key] * vehicle_info_dict[model].range)

        # NUSE <= USE
        for key in v_use_keys:
            expression = 0
            for nuse_key in use_nuse_mapper[key]:
                expression += nuse_vars[nuse_key]
            mdl.add_constraint(expression <= v_use_var[key])

        # Demand Satisfaction in another way
        # PLEASE PLEASE
        # for ysb,vsikfb in feasible_vehicle_dict.items():
        #     # use_year=ysb[0]
        #     # sbucket=ysb[1]
        #     # dbucket=ysb[2]
        #     lhs_expression = 0
        #     for feasible_vehicle in vsikfb:
        #         current_key=list(feasible_vehicle)
        #         current_key.append("NUSE")
        #         current_key=tuple(current_key)
        #         lhs_expression += nuse_vars[current_key] * vehicle_info_dict[(feasible_vehicle[0],feasible_vehicle[1],feasible_vehicle[2])].range
        #     mdl.add_constraint(lhs_expression >= demand_dict[ysb])
        #     # print(lhs_expression >= demand_dict[(year,sbucket,dbucket)])

        #Carbon Emission Constraint
        eps = 1
        CEExpr_dict={}
        excess_carbon_dict = {}
        for year in range(lower_year,upper_year):
            CEExpr_dict[year]=0
            excess_carbon_dict[year] = [[],0]
        for key in distance_covered_keys:
            model=(key[0],key[1],key[2])
            year_under=key[3]
            fuel_type=key[4]
            
            # expression += (distance_distribution_vars[key] +1)* fuels_dict[(year,fuel_type)][0] * consumption_dict[(model,fuel_type)]
            CEExpr_dict[year_under]+= (dc_vars[key]* fuels_dict[(year_under,fuel_type)][0] * consumption_dict[(model[0],model[1],model[2],fuel_type)]) +eps
            excess_carbon_dict[year_under][0].append((key,fuels_dict[(year_under,fuel_type)][0] * consumption_dict[(model[0],model[1],model[2],fuel_type)],eps))
            #CEExpr_dict[year_under]+= (dc_vars[key]* fuels_dict[(year_under,fuel_type)][0] * consumption_dict[(model[0],model[1],model[2],fuel_type)]) 
        
        if json_params_obj.json_carbon_constrainer_toggle == True:
            for year_under,ce_emitted in CEExpr_dict.items():
                mdl.add_constraint(ce_emitted <= CELimits_dict[year_under] - ((json_params_obj.json_carbon_constrainer/100)*CELimits_dict[year_under]))
        elif json_params_obj.json_year_wise_carbon_achiever_green_slow_toggle == True:
            for year_under,ce_emitted in CEExpr_dict.items():
                if year_under not in range(other_params_obj.carbon_lower_yr, other_params_obj.carbon_upper_yr):
                    mdl.add_constraint(ce_emitted <= CELimits_dict[year_under])
                else:
                    mdl.add_constraint(ce_emitted <= CELimits_dict[year_under] - ((other_params_obj.year_wise_carbon_achiever_green_slow_data[year_under]/100)*CELimits_dict[year_under]))
        elif json_params_obj.json_year_wise_carbon_achiever_green_fast_toggle == True:
            for year_under,ce_emitted in CEExpr_dict.items():
                if year_under not in range(other_params_obj.carbon_lower_yr, other_params_obj.carbon_upper_yr):
                    mdl.add_constraint(ce_emitted <= CELimits_dict[year_under])
                else:
                    mdl.add_constraint(ce_emitted <= CELimits_dict[year_under] - ((other_params_obj.year_wise_carbon_achiever_green_fast_data[year_under]/100)*CELimits_dict[year_under]))
        elif json_params_obj.json_carbon_relaxer_toggle == True:
            for year_under,ce_emitted in CEExpr_dict.items():
                mdl.add_constraint(ce_emitted <= CELimits_dict[year_under] + ((json_params_obj.json_carbon_relaxer/100)*CELimits_dict[year_under]))
                excess_carbon_dict[year_under][1] += (ce_emitted - CELimits_dict[year_under])
        else:
            for year_under,ce_emitted in CEExpr_dict.items():
                mdl.add_constraint(ce_emitted <= CELimits_dict[year_under])
        
        z_carbon_keys = range(lower_year,upper_year)
        z_carbon = mdl.continuous_var_dict(z_carbon_keys,name="zc",lb=0)

        dp_keys = []
        for year in range(lower_year, upper_year):
            for sb in ["S1","S2","S3","S4"]:
                for db in ["D1","D2","D3","D4"]:
                    dp_keys.append((year,sb,db))

        dp_vars = mdl.continuous_var_dict(dp_keys, name ="dp", lb = 0)
        if json_params_obj.json_demand_uncertainty == True:
            uncertain_demand_distribution = generate_scenarios_demand(demand_dict, json_params_obj)
            for k,v in demand_dict.items():
                expression1 = 0
                for dkey in distance_covered_keys:
                    if dkey[3] == k[0] and dkey[1] == k[1] and dkey[5] == k[2]:
                        expression1 += dc_vars[dkey]
                mdl.add_constraint(dp_vars[k] >= uncertain_demand_distribution[k] - expression1)
                mdl.add_constraint(dp_vars[k] >= 0)
        else:
            for k,v in demand_dict.items():
                mdl.add_constraint(dp_vars[k] >= 0)
                mdl.add_constraint(dp_vars[k] <= 0)




        for year in range(lower_year,upper_year):
            mdl.add_constraint(z_carbon[year]>=excess_carbon_dict[year][1])
            # print(z_carbon[year]>=excess_carbon_dict[year][1])
            mdl.add_constraint(z_carbon[year]>=0)

        #Demand Satisfaction Constraint
        for ysb,vsikfb in feasible_vehicle_dict.items():
            #@31
            lhs_expression = 0
            for feasible_vehicle in vsikfb:
                dc_key=list(feasible_vehicle)
                dc_key.append("DC")
                dc_key=tuple(dc_key)
                lhs_expression += dc_vars[dc_key]
            mdl.add_constraint(lhs_expression >= demand_dict[ysb])

        #Max Sell Constraint
        for year_ce in range(lower_year,upper_year-1):
            lhs_expression=0
            rhs_expression=0
            for sell_key in v_sell_keys:
                if sell_key[3]==year_ce:
                    lhs_expression+=v_sell_var[sell_key]
            for use_key in v_use_keys:
                if use_key[3]==year_ce:
                    rhs_expression+=v_use_var[use_key]
            mdl.add_constraint(lhs_expression <= (json_params_obj.json_vehicle_retention_percent/100) * rhs_expression)
        
        #FULL BEV ENFORCEMENT CONSTRAINT - STRAIGHT 100% from year i
        if json_params_obj.json_full_bev_enforcement== True:
            year_of_enforcement = json_params_obj.json_year_of_enforcement
            satisfiable_dict = other_params_obj.satisfiable_dict
            for k,v in satisfiable_dict.items():
                satisfiable_dict[k] = dbucket_creator(v)
            for key in vehicle_distribution_keys:
                dbucket = key[5]
                usage_year = key[3]
                drivetrain = key[0]
                if dbucket in satisfiable_dict[usage_year] and drivetrain != "BEV" and usage_year >= year_of_enforcement:
                    mdl.add_constraint(nuse_vars[key]>=0)
                    mdl.add_constraint(nuse_vars[key]<=0)
        elif json_params_obj.json_full_bev_enforcement == False:
            year_wise_dist_vars = {}
            year_wise_dist_bev_vars = {}
            bev_lower_year = other_params_obj.bev_lower_year
            bev_upper_year = other_params_obj.bev_upper_year
            for year in range(lower_year, upper_year):
                year_wise_dist_vars[year] = 0
                year_wise_dist_bev_vars [year] = 0
            for key in vehicle_distribution_keys:
                year_wise_dist_vars[key[3]] += nuse_vars[key]
                if key[0] =="BEV":
                    year_wise_dist_bev_vars[key[3]] += nuse_vars[key]
            
            if json_params_obj.json_relaxed_BEV_enforcement == True:
                relaxed_lb = other_params_obj.relaxed_lb
                if json_params_obj.json_relaxed_BEV_enforcement_ub_constraining == False:
                    relaxed_ub = other_params_obj.relaxed_ub_uc
                elif json_params_obj.json_relaxed_BEV_enforcement_ub_constraining == True:
                    relaxed_ub = other_params_obj.relaxed_ub
                for bev_year in range(bev_lower_year, bev_upper_year):
                    mdl.add_constraint((year_wise_dist_bev_vars[bev_year]) >= ((relaxed_lb[bev_year]/100) * year_wise_dist_vars[bev_year]))
                    mdl.add_constraint((year_wise_dist_bev_vars[bev_year]) <= ((relaxed_ub[bev_year]/100) * year_wise_dist_vars[bev_year]))
            elif json_params_obj.json_fast_BEV_enforcement == True:
                fast_lb = other_params_obj.fast_lb
                if json_params_obj.json_fast_BEV_enforcement_ub_constraining == False:
                    fast_ub = other_params_obj.fast_ub_uc
                elif json_params_obj.json_fast_BEV_enforcement_ub_constraining == True:
                    fast_ub = other_params_obj.fast_ub
                for bev_year in range(bev_lower_year, bev_upper_year):
                    mdl.add_constraint((year_wise_dist_bev_vars[bev_year]) >= ((fast_lb[bev_year]/100) * year_wise_dist_vars[bev_year]))
                    mdl.add_constraint((year_wise_dist_bev_vars[bev_year]) <= ((fast_ub[bev_year]/100) * year_wise_dist_vars[bev_year]))
            

        #Fleet Composition Constraint - Simple
        if json_params_obj.json_simple_fleet_composition == True:
            all_veh_dict = {}
            bev_veh_dict = {}

            for year in range(lower_year, upper_year):
                all_veh_dict[year] = 0
                bev_veh_dict[year] = 0

            for key in v_use_keys:
                dt = key[0]
                use_year = key[3]

                all_veh_dict[use_year] += v_use_var[key]
                if dt=="BEV":
                    bev_veh_dict[use_year] += v_use_var[key]
                
            for year in range(lower_year, upper_year):
                mdl.add_constraint(bev_veh_dict[year] <= (other_params_obj.simple_fleet_composition_data[year]/100) *all_veh_dict[year])
     

        cheapest_veh_model_dict = cheapest_veh_model(vehicle_info_dict, lower_year, upper_year)   
        
        mdl_var_params_obj = mdl_var_params_class(distance_covered_keys,v_buy_keys, vehicle_info_dict, v_sell_keys, resale_dict, v_use_keys, maintenance_dict, insurance_dict, excess_carbon_dict, vehicle_distribution_keys, fuels_dict, consumption_dict, cheapest_veh_model_dict, z_carbon_keys, dp_keys, demand_dict, lower_year, upper_year) 
        buy_costs, buy_costs_dict, sell_revenue, sell_revenue_dict, maintenance_insurance_cost, maintenance_insurance_cost_dict, maintenance_bevrsb_cost, maintenance_bevrsb_cost_dict,  distance_costs, distance_costs_dict, z_carbon_cost, z_carbon_cost_dict, BEV_final_cost, BEV_distance_dict, demand_penalty_costs, demand_penalty_costs_dict = obj_retriever(dc_vars, v_buy_var,  v_sell_var, v_use_var, nuse_vars,  z_carbon, dp_vars, other_params_obj, mdl_var_params_obj, json_params_obj)
        
        mdl.set_objective("min",buy_costs-sell_revenue+distance_costs+maintenance_insurance_cost + maintenance_bevrsb_cost + BEV_final_cost + z_carbon_cost + demand_penalty_costs)

        from docplex.mp.model import Model

        overall_sols=[]
        timelim  = 3600*2
        eps_time = 0.2*timelim
        
        mdl.parameters.timelimit=timelim - eps_time
        mdl.parameters.benders.strategy = 0

        mdl.parameters.emphasis.mip = 2
        mdl.parameters.mip.cuts.mircut=2
        mdl.parameters.mip.cuts.gomory = 2
        mdl.parameters.mip.cuts.liftproj = 3

        mdl.parameters.mip.limits.solutions=1
        ct = 1
        start_time = time.time()
        elapsed_time = 0




        while (elapsed_time <= timelim - eps_time):
            if ct==1:
                sol=mdl.solve(log_output=True)
            else:
                warm_starter_cplex(mdl, save_sol, v_buy_var, v_sell_var, v_use_var, nuse_vars, dc_vars,  z_carbon, dp_vars)
                sol=mdl.solve(log_output=True)
            obj = sol.get_objective_value()
            optgap = (mdl.solve_details.mip_relative_gap)*100
            obj_json = jsonify_data(obj)
            optgap_json = jsonify_data(optgap)
            save_pool_to_file(obj_json,optgap_json,file_params_obj)
            print("objective = ",sol.get_objective_value())
            print("best bound = ",mdl.solve_details.best_bound)
            print("mip gap = ",mdl.solve_details.mip_relative_gap)  
            print("status : ",mdl.solve_details.status)  
            save_sol=create_sol(mdl,nuse_vars,v_buy_var,v_sell_var,dc_vars,v_use_var,vehicle_distribution_keys,v_buy_keys,v_sell_keys,distance_covered_keys,v_use_keys,z_carbon,z_carbon_keys,dp_vars,dp_keys)
            overall_sols.append(save_sol)
            ct+=1
            end_time = time.time()
            elapsed_time = end_time - start_time
            if ("optimal solution" in str(mdl.solve_details.status)):
                break

        save_sol=create_sol(mdl,nuse_vars,v_buy_var,v_sell_var,dc_vars,v_use_var,vehicle_distribution_keys,v_buy_keys,v_sell_keys,distance_covered_keys,v_use_keys,z_carbon,z_carbon_keys,dp_vars,dp_keys)
        export_to_csv(save_sol, lower_year, upper_year, file_params_obj)
        overall_sols.append(save_sol)
        # print("objective = ",sol.get_objective_value())
        print("Objective value : ",sol.objective_value)

        distance_costs_dict,buy_costs_dict,sell_revenue_dict,maintenance_insurance_cost_dict, maintenance_bevrsb_cost_dict_val, excess_carbon_dict_val, BEV_distance_dict_val, z_carbon_cost_dict, demand_penalty_costs_dict = cost_modifier(distance_costs_dict,buy_costs_dict,sell_revenue_dict,maintenance_insurance_cost_dict,maintenance_bevrsb_cost_dict, excess_carbon_dict, BEV_distance_dict, z_carbon_cost_dict, demand_penalty_costs_dict, CELimits_dict, other_params_obj, save_sol )                         
        rpc = route_params_class(distance_costs_dict, buy_costs_dict, sell_revenue_dict, maintenance_insurance_cost_dict, maintenance_bevrsb_cost_dict_val, excess_carbon_dict_val, BEV_distance_dict_val, z_carbon_cost_dict, demand_penalty_costs_dict, save_sol,  lower_year, upper_year)
        rcc = routes_creator_class(rpc)
        rcjc = routes_creator_json_class(rcc,file_params_obj)

        # print("RSB Breakdown = ", rcc.maintenance_bevrsb_cost_final)
        # print("Rent Costs :", rcc.BEV_distance_redundancy_cost_final)
        # print("Carbon Cost : ", rcc.final_carbon_penalty)
        # print("Demand Penalty Cost : ", rcc.demand_penalty)
        # print(rcc.yearly_cost_splitup, rcc.yearly_trends_dict)

        return save_sol, sol.get_objective_value()

import argparse


def main():
    parser = argparse.ArgumentParser(description='Process some parameters.')
    parser.add_argument('--userid', type=str, required=True, help='First parameter')
    parser.add_argument('--modelid', type=str, required=True, help='Second parameter')

    args = parser.parse_args()

    sc_class = shell_class(args.userid, args.modelid)
    sc_class.shell_solve()

if __name__ == '__main__':
    main()
