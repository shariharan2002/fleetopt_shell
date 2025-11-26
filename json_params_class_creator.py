import json

class json_params_class:
    def __init__(self,file_params_obj):
        self.json_bev_max_sale_year = 10
        self.json_lng_max_sale_year = 10
        self.json_diesel_max_sale_year = 10
        self.json_bev_retirement = False
        self.json_demand_uncertainty = False
        self.json_cost_uncertainty   = False
        self.json_demand_distribution = "Uniform"
        self.json_cost_distribution = "Uniform"
        self.json_full_bev_enforcement = False
        self.json_year_of_enforcement = 2025
        self.json_relaxed_BEV_enforcement = False
        self.json_relaxed_BEV_enforcement_ub_constraining = False
        self.json_fast_BEV_enforcement = False
        self.json_fast_BEV_enforcement_ub_constraining = False
        # self.json_custom_BEV_enforcement = False
        # self.json_custom_BEV_enforcement_ub_constraining = False
        self.json_rsb_breakdown = False
        self.json_carbon_constrainer_toggle = False
        self.json_carbon_constrainer = 10
        self.json_year_wise_carbon_achiever_green_fast_toggle = False
        self.json_year_wise_carbon_achiever_green_slow_toggle = False
        self.json_carbon_relaxer_toggle = False
        self.json_carbon_relaxer = 10
        self.json_vehicle_retention_percent = 20
        self.json_bev_redundancy = False
        self.json_simple_fleet_composition = False
        self.json_bev_sale_cost_profile = False
        self.json_csv_url = "https://pub-06a3c152459442c4b04c4870d49d98f2.r2.dev/demand.csv"
        self.update_from_json(file_params_obj)
    

    def update_from_json(self, file_params_obj):
        file_path = file_params_obj.input_json_path +"\\"+file_params_obj.user_id+"_"+file_params_obj.model_id+"_input.json"
        # self.print_params()
        try:
            with open(file_path, 'r') as file:
                data = json.load(file)
                for key, value in data.items():
                    if hasattr(self, key):
                        setattr(self, key, value)
            # self.print_params()
        except FileNotFoundError:
            print(f"File {file_path} not found.")
        except json.JSONDecodeError:
            print(f"Error decoding JSON from file {file_path}.")
    
    def print_params(self):
        print("Parameters:")
        print(f"  BEV Max Sale Year: {self.json_bev_max_sale_year}")
        print(f"  LNG Max Sale Year: {self.json_lng_max_sale_year}")
        print(f"  Diesel Max Sale Year: {self.json_diesel_max_sale_year}")
        print(f"  BEV Retirement: {self.json_bev_retirement}")
        print(f"  Demand Uncertainty: {self.json_demand_uncertainty}")
        print(f"  Cost Uncertainty: {self.json_cost_uncertainty}")
        print(f"  Demand Distribution: {self.json_demand_distribution}")
        print(f"  Cost Distribution: {self.json_cost_distribution}")
        print(f"  Full BEV Enforcement: {self.json_full_bev_enforcement}")
        print(f"  Year of Enforcement: {self.json_year_of_enforcement}")
        print(f"  Relaxed BEV Enforcement: {self.json_relaxed_BEV_enforcement}")
        print(f"  Relaxed BEV Enforcement UB Constraining: {self.json_relaxed_BEV_enforcement_ub_constraining}")
        print(f"  Fast BEV Enforcement: {self.json_fast_BEV_enforcement}")
        print(f"  Fast BEV Enforcement UB Constraining: {self.json_fast_BEV_enforcement_ub_constraining}")
        print(f"  RSB Breakdown: {self.json_rsb_breakdown}")
        print(f"  Carbon Constrainer Toggle: {self.json_carbon_constrainer_toggle}")
        print(f"  Carbon Constrainer: {self.json_carbon_constrainer}")
        print(f"  Year-Wise Carbon Achiever Green Fast Toggle: {self.json_year_wise_carbon_achiever_green_fast_toggle}")
        print(f"  Year-Wise Carbon Achiever Green Slow Toggle: {self.json_year_wise_carbon_achiever_green_slow_toggle}")
        print(f"  Carbon Relaxer Toggle: {self.json_carbon_relaxer_toggle}")
        print(f"  Carbon Relaxer: {self.json_carbon_relaxer}")
        print(f"  Vehicle Retention Percent: {self.json_vehicle_retention_percent}")
        print(f"  BEV Redundancy: {self.json_bev_redundancy}")
        print(f"  Simple Fleet Composition: {self.json_simple_fleet_composition}")
        print(f"  BEV Sale Cost Profile: {self.json_bev_sale_cost_profile}")



        

