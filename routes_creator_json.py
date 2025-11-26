import json

class routes_creator_json_class:
    def __init__(self,rcc, file_params_obj):
        self.yearly_trends_dict_json = self.jsonify_data(rcc.yearly_trends_dict)
        self.yearly_cost_splitup_json = self.jsonify_data(rcc.yearly_cost_splitup)
        self.final_carbon_penalty_json = self.jsonify_data(rcc.final_carbon_penalty)
        self.maintenance_bevrsb_cost_final_json = self.jsonify_data(rcc.maintenance_bevrsb_cost_final)
        self.BEV_distance_redundancy_cost_final_json = self.jsonify_data(rcc.BEV_distance_redundancy_cost_final)
        self.demand_penalty_json = self.jsonify_data(rcc.demand_penalty)
        self.st_bsu_dt_qty_json = self.jsonify_data(rcc.st_bsu_dt_qty)
        self.st_bsu_dt_cost_json = self.jsonify_data(rcc.st_bsu_dt_cost)
        self.st_fuel_cost_json= self.jsonify_data(rcc.st_fuel_cost)
        self.st_dem_fuel_cost_json = self.jsonify_data(rcc.st_dem_fuel_cost)
        self.st_dem_dc_json = self.jsonify_data(rcc.st_dem_dc)
        self.st_dem_n_json = self.jsonify_data(rcc.st_dem_n)
        self.st_cards_json = self.jsonify_data(rcc.st_cards)
        self.save_to_file(file_params_obj)

    def jsonify_data(self, data):
        json_data = json.dumps(data, indent=4)
        return json_data
    
    def save_to_file(self, file_params_obj):
        file_path = file_params_obj.output_json_path +"\\"+file_params_obj.user_id+"_"+file_params_obj.model_id+"_output.json"
        combined_data = {
            'yearly_trends_dict_json': json.loads(self.yearly_trends_dict_json),
            'yearly_cost_splitup_json': json.loads(self.yearly_cost_splitup_json),
            'final_carbon_penalty_json': json.loads(self.final_carbon_penalty_json),
            'maintenance_bevrsb_cost_final_json' :json.loads(self.maintenance_bevrsb_cost_final_json),
            'BEV_distance_redundancy_cost_final_json':json.loads(self.BEV_distance_redundancy_cost_final_json),
            'demand_penalty_json':json.loads(self.demand_penalty_json),
            'st_bsu_dt_qty_json': json.loads(self.st_bsu_dt_qty_json),
            'st_bsu_dt_cost_json': json.loads(self.st_bsu_dt_cost_json),
            'st_fuel_cost_json': json.loads(self.st_fuel_cost_json),
            'st_dem_fuel_cost_json': json.loads(self.st_dem_fuel_cost_json),
            'st_dem_dc_json': json.loads(self.st_dem_dc_json),
            'st_dem_n_json': json.loads(self.st_dem_n_json),
            'st_cards_json':json.loads(self.st_cards_json),
        }
        
        with open(file_path, 'w') as file:
            json.dump(combined_data, file, indent=4)