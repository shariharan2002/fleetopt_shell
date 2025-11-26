class route_params_class:
    def __init__(self, distance_costs_dict, buy_costs_dict, sell_revenue_dict, maintenance_insurance_cost_dict, maintenance_bevrsb_cost_dict_val, excess_carbon_dict_val, BEV_distance_dict_val, z_carbon_cost_dict, demand_penalty_costs_dict,  save_sol,  lower_year, upper_year):
        self.distance_costs_dict = distance_costs_dict
        self.buy_costs_dict = buy_costs_dict
        self.sell_revenue_dict = sell_revenue_dict
        self.maintenance_insurance_cost_dict = maintenance_insurance_cost_dict
        self.maintenance_bevrsb_cost_dict_val = maintenance_bevrsb_cost_dict_val
        self.excess_carbon_dict_val = excess_carbon_dict_val
        self.save_sol = save_sol
        self.BEV_distance_dict_val = BEV_distance_dict_val
        self.z_carbon_cost_dict = z_carbon_cost_dict
        self.demand_penalty_costs_dict = demand_penalty_costs_dict
        self.lower_year = lower_year 
        self.upper_year = upper_year
        