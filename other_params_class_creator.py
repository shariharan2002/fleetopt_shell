class other_params_class:
    def __init__(self):
        self.lower_year = 2023
        self.upper_year = 2039
        self.sb_list = ["S1","S2","S3","S4"]
        self.db_list = ["D1","D2","D3","D4"]

        self.satisfiable_dict = {2023:"D1",2024:"D1",2025:"D1",2026:"D2",2027:"D2",2028:"D2",2029:"D3",2030:"D3",2031:"D3",2032:"D4",2033:"D4",2034:"D4",2035:"D4",2036:"D4",2037:"D4",2038:"D4"}
        self.bev_lower_year = 2026
        self.bev_upper_year = 2032
        self.relaxed_lb = {2026 : 30, 2027 : 30, 2028 : 30, 2029 : 40, 2030: 40, 2031: 40}
        self.relaxed_ub_uc = {2026 : 100, 2027 : 100, 2028 : 100, 2029 : 100, 2030: 100, 2031: 100}
        self.relaxed_ub = {2026 : 50, 2027 : 50, 2028 : 50, 2029 : 60, 2030: 60, 2031: 60}
        self.fast_lb = {2026 : 40, 2027 : 40, 2028 : 40, 2029 : 60, 2030: 60, 2031: 60}
        self.fast_ub_uc = {2026 : 100, 2027 : 100, 2028 : 100, 2029 : 100, 2030: 100, 2031: 100}
        self.fast_ub = {2026 : 80, 2027 : 80, 2028 : 80, 2029 : 100, 2030: 100, 2031: 100}

        self.carbon_lower_yr = 2023
        self.carbon_upper_yr = 2033
        self.year_wise_carbon_achiever_green_fast_data = {2023:30,2025:30,2026:30,2027:40,2028:40,2029:40,2030:50,2031:60,2032:60}
        self.year_wise_carbon_achiever_green_slow_data = {2023:5,2025:5,2026:10,2027:10,2028:15,2029:15,2030:20,2031:25,2032:30}

        self.year_wise_carbon_penalty_percent = {2023: 5, 2024:10, 2025:15, 2026:20, 2027:25, 2028:30, 2029:35, 2030:40, 2031:40, 2032: 50, 2033:60, 2034:60, 2035:70, 2036:70, 2037:70, 2038:70}
        self.carbon_emission_penalty = 5

        self.rsb_data = {2023:60, 2024:60, 2025:60, 2026:50, 2027:50, 2028:50, 2029:40, 2030:40, 2031:40, 2032:30, 2033:30, 2034:30, 2035:20, 2036:10, 2037:10, 2038:5}
        # self.default_rsb_data = {2023:0, 2024:0, 2025:0, 2026:0, 2027:0, 2028:0, 2029:0, 2030:0, 2031:0, 2032:0, 2033:0, 2034:0, 2035:0, 2036:0, 2037:0, 2038:0}

        self.rsb_map = self.rsb_map_calculator(self.rsb_data,False)
        self.rsb_map_default = self.rsb_map_calculator(self.rsb_data,True)

        self.yearwise_bev_redundancy_data = {2023:60,2024:60,2025:50,2026:50,2027:40,2028:40,2029:30,2030:30,2031:20, 2032:20, 2033:10, 2034:10, 2035:0, 2036:0, 2037:0, 2038:0}
        self.bev_redundancy_data = self.calculate_bev_redundancy_data(self.yearwise_bev_redundancy_data, False)
        self.bev_redundancy_data_default = self.calculate_bev_redundancy_data(self.yearwise_bev_redundancy_data, True)

        self.simple_fleet_composition_data = {2023:30, 2024:30, 2025:40, 2026:40, 2027:50, 2028:50, 2029:60, 2030:60, 2031:70, 2032:70, 2032:70, 2033:70, 2034:70, 2035:70, 2036:70, 2037:70, 2038:70}

        self.bev_sale_cost_profile = {2023:-10, 2024:-8, 2025:-6, 2026: -6, 2027:-4, 2028:-2, 2029:0, 2030:2, 2031:2, 2032:4, 2033:4, 2034:6, 2035:6, 2036:8, 2037:8, 2038:8 }

    def rsb_map_calculator(self,rsb_data,default_case=False):
        sb_list = ["S1","S2","S3","S4"]
        db_list = ["D1","D2","D3","D4"]
        rsb_map = {}
        for year in rsb_data.keys():
            for sb in sb_list:
                for db in db_list:
                    if default_case == False:
                        rsb_map[(year,sb,db)] =((int(sb[-1]) * 0.7) + (int(db[-1])*0.3)) * (rsb_data[year]/100)
                    else:
                        rsb_map[(year,sb,db)] = 0
        return rsb_map

    def calculate_bev_redundancy_data(self, yearwise_bev_redundancy_data,default_case= False):
        sb_list = ["S1","S2","S3","S4"]
        db_list = ["D1","D2","D3","D4"]
        redundancy_map = {}
        for year in yearwise_bev_redundancy_data.keys():
            for sb in sb_list:
                for db in db_list:
                    if default_case == False:
                        redundancy_map[(year,sb,db)] =((int(sb[-1]) * 0.7) + (int(db[-1])*0.3)) * (yearwise_bev_redundancy_data[year])
                    else:
                        redundancy_map[(year,sb,db)] = 0


        return redundancy_map

