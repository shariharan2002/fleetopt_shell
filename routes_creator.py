# import pickle
# def read_pickle(pickle_path):
#     data =""
#     with open(pickle_path,"rb") as file:
#         data = pickle.load(file)
#     return data
import copy
class routes_creator_class:
    def __init__(self,rpc):
        self.yearly_trends_dict = self.yearly_trends_creator(rpc)
        self.yearly_cost_splitup = self.yearly_cost_splitup_creator(rpc)
        self.final_carbon_penalty = self.final_carbon_penalty_creator(rpc)
        self.maintenance_bevrsb_cost_final = self.maintenance_bevrsb_cost_final_creator(rpc)
        self.BEV_distance_redundancy_cost_final = self.BEV_distance_redundancy_cost_final_creator(rpc)
        self.demand_penalty = self.demand_penalty_creator(rpc)
        
        self.st_bsu_dt_qty = self.st_bsu_dt_qty_creator(rpc)
        self.st_bsu_dt_cost = self.st_bsu_dt_cost_creator(rpc)
        self.st_fuel_cost = self.st_fuel_cost_creator(rpc)
        self.st_dem_fuel_cost = self.st_dem_fuel_cost_creator(rpc)
        self.st_dem_dc,self.st_dem_n = self.st_dem_dc_n_creator(rpc)
        self.st_cards = self.st_cards_creator(rpc,self.yearly_trends_dict)
    

    def yearly_trends_creator(self,rpc):
        year_dc_cost_mapper = {}
        year_buy_cost_mapper = {}
        year_sell_rev_mapper = {}
        year_mi_cost_mapper = {}

        lower_year = rpc.lower_year
        upper_year = rpc.upper_year
        for year in range(lower_year, upper_year):
            year_dc_cost_mapper[year] = 0
            year_buy_cost_mapper[year] = 0
            year_sell_rev_mapper[year] = 0
            year_mi_cost_mapper[year] = 0
        
        for k,v in rpc.distance_costs_dict.items():
            year_dc_cost_mapper[k[3]] += v
        for k,v in rpc.buy_costs_dict.items():
            year_buy_cost_mapper[k[2]] += v
        for k,v in rpc.sell_revenue_dict.items():
            year_sell_rev_mapper[k[3]] += v
        for k,v in rpc.maintenance_insurance_cost_dict.items():
            year_mi_cost_mapper[k[3]] += v
        
        for year in range(lower_year, upper_year):
            year_dc_cost_mapper[year] = int(round(year_dc_cost_mapper[year]))
            year_buy_cost_mapper[year] = int(round(year_buy_cost_mapper[year]))
            year_sell_rev_mapper[year] = int(round(year_sell_rev_mapper[year]))
            year_mi_cost_mapper[year] = int(round(year_mi_cost_mapper[year]))
        
        final_dict = {"DC":year_dc_cost_mapper, "BUY":year_buy_cost_mapper, "SELL":year_sell_rev_mapper, "MI":year_mi_cost_mapper}
        return final_dict
    
    def yearly_cost_splitup_creator(self, rpc):
        final_dict = {"DC":0,"BUY":0,"SELL":0,"MI":0}
        for k,v in rpc.distance_costs_dict.items():
            final_dict["DC"] += v
        for k,v in rpc.buy_costs_dict.items():
            final_dict["BUY"] += v
        for k,v in rpc.sell_revenue_dict.items():
            final_dict["SELL"] += v
        for k,v in rpc.maintenance_insurance_cost_dict.items():
            final_dict["MI"] += v
            
        for k,v in final_dict.items():
            final_dict[k] = int(round(v))
        return final_dict
    
    def final_carbon_penalty_creator(self, rpc):
        # final_carbon_penalty = 0
        # for k,v in rpc.excess_carbon_dict_val.items():
        #     if v>=0:
        #         final_carbon_penalty += v
        final_carbon_penalty = sum(rpc.z_carbon_cost_dict.values())
        return int(round(final_carbon_penalty))
    

    def maintenance_bevrsb_cost_final_creator(self, rpc):
        return int(round(sum(rpc.maintenance_bevrsb_cost_dict_val.values())))
    
    def BEV_distance_redundancy_cost_final_creator(self,rpc):
        return int(round(sum(rpc.BEV_distance_dict_val.values())))
    
    def demand_penalty_creator(self,rpc):
        return int(round(sum(rpc.demand_penalty_costs_dict.values())))
    
    def st_bsu_dt_qty_creator(self, rpc):
        lower_year = rpc.lower_year
        upper_year = rpc.upper_year
        final_dict = {}
        
        for year in range(lower_year, upper_year):
            dt_dict = {"BEV":0,"LNG":0,"Diesel":0}
            bsu_dict = {"BUY":copy.deepcopy(dt_dict),"SELL":copy.deepcopy(dt_dict),"USE":copy.deepcopy(dt_dict)}
            final_dict[year] = copy.deepcopy(bsu_dict)
        for k,v in rpc.save_sol["USE"].items():
            use_year = k[3]
            drivetrain = k[0]
            final_dict[use_year]["USE"][drivetrain] += v
        for k,v in rpc.save_sol["BUY"].items():
            buy_year = k[2]
            drivetrain = k[0]
            final_dict[buy_year]["BUY"][drivetrain] += v
        for k,v in rpc.save_sol["SELL"].items():
            sell_year = k[3]
            drivetrain = k[0]
            final_dict[sell_year]["SELL"][drivetrain] += v
        
        for k1,v1 in final_dict.items():
            for k2,v2 in final_dict[k1].items():
                for k3,v3 in final_dict[k1][k2].items():
                    final_dict[k1][k2][k3] = int(round(v3))
        return final_dict
    
    def st_bsu_dt_cost_creator(self, rpc):
        lower_year = rpc.lower_year
        upper_year = rpc.upper_year
        final_dict = {}
        
        for year in range(lower_year, upper_year):
            dt_dict = {"BEV":0,"LNG":0,"Diesel":0}
            bsu_dict = {"BUY":copy.deepcopy(dt_dict),"SELL":copy.deepcopy(dt_dict),"DC":copy.deepcopy(dt_dict),"MI":copy.deepcopy(dt_dict)}
            final_dict[year] = copy.deepcopy(bsu_dict)
        for k,v in rpc.maintenance_insurance_cost_dict.items():
            use_year = k[3]
            drivetrain = k[0]
            final_dict[use_year]["MI"][drivetrain] += v
        for k,v in rpc.buy_costs_dict.items():
            buy_year = k[2]
            drivetrain = k[0]
            final_dict[buy_year]["BUY"][drivetrain] += v
        for k,v in rpc.sell_revenue_dict.items():
            sell_year = k[3]
            drivetrain = k[0]
            final_dict[sell_year]["SELL"][drivetrain] += v
        for k,v in rpc.distance_costs_dict.items():
            use_year = k[3]
            drivetrain = k[0]
            final_dict[use_year]["DC"][drivetrain] += v
        
        for k1,v1 in final_dict.items():
            for k2,v2 in final_dict[k1].items():
                for k3,v3 in final_dict[k1][k2].items():
                    final_dict[k1][k2][k3] = int(round(v3))
        return final_dict
    
    def st_fuel_cost_creator(self,rpc):
        lower_year = rpc.lower_year 
        upper_year = rpc.upper_year 
        final_dict ={}
        for year in range(lower_year, upper_year):
            fuel_dict = {"Electricity":0,"HVO":0,"B20":0,"LNG":0,"BioLNG":0}
            final_dict[year] = copy.deepcopy(fuel_dict)
        
        for k,v in rpc.distance_costs_dict.items():
            use_year = k[3]
            fuel_type = k[4]
            final_dict[use_year][fuel_type] += v
        for k1,v1 in final_dict.items():
            for k2,v2 in final_dict[k1].items():
                final_dict[k1][k2] = int(round(v2))
        return final_dict
    def st_dem_fuel_cost_creator(self, rpc):
        lower_year = rpc.lower_year 
        upper_year = rpc.upper_year 
        final_dict ={}
        sb_list = ["S1","S2","S3","S4"]
        db_list = ["D1","D2","D3","D4"]

        for year in range(lower_year, upper_year):
            dem_dict ={}
            fuel_dict = {"Electricity":0,"B20":0,"HVO":0,"LNG":0,"BioLNG":0}
            for sb in sb_list:
                dem_dict[sb] = {}
                for db in db_list:
                    dem_dict[sb][db] =copy.deepcopy(fuel_dict)
            
            final_dict[year] = copy.deepcopy(dem_dict)
        for k,v in rpc.distance_costs_dict.items():
            use_year = k[3]
            fuel_type = k[4]
            sb = k[1]
            db = k[5]
            # sb_db_tuple = (sb,db)
            final_dict[use_year][sb][db][fuel_type] += v
        for k1,v1 in final_dict.items():
            for k2,v2 in final_dict[k1].items():
                for k3,v3 in final_dict[k1][k2].items():
                    for k4,v4 in final_dict[k1][k2][k3].items():
                        final_dict[k1][k2][k3][k4] = int(round(v4))
        return final_dict
    


    def st_dem_dc_n_creator(self,rpc):
        lower_year = rpc.lower_year 
        upper_year = rpc.upper_year 
        final_dict = {}
        final_dict_N ={}
        final_dict_DC = {}
        sb_list = ["S1","S2","S3","S4"]
        db_list = ["D1","D2","D3","D4"]

        for year_U in range(lower_year,upper_year):
            final_dict_N[year_U] = {}
            final_dict_DC[year_U] = {}
            for year_B in range(lower_year, upper_year):
                dem_dict ={}
                dt_dict = {"BEV":0,"Diesel":0,"LNG":0}
                for sb in sb_list:
                    dem_dict[sb] = {}
                    for db in db_list:
                        dem_dict[sb][db] = copy.deepcopy(dt_dict)
                final_dict_N[year_U][year_B] = copy.deepcopy(dem_dict)
                final_dict_DC[year_U][year_B] = copy.deepcopy(dem_dict)

        for k,v in rpc.save_sol["DC"].items():
            buy_year = k[2]
            use_year = k[3]
            dt = k[0]
            sb = k[1]
            db = k[5]
            # sb_db_tuple = (sb,db)
            final_dict_DC[use_year][buy_year][sb][db][dt] += v

        for k,v in rpc.save_sol["NUSE"].items():
            buy_year = k[2]
            use_year = k[3]
            dt = k[0]
            sb = k[1]
            db = k[5]
            # sb_db_tuple = (sb,db)
            final_dict_N[use_year][buy_year][sb][db][dt] += v
        
        for k1,v1 in final_dict_DC.items():
            for k2,v2 in final_dict_DC[k1].items():
                for k3,v3 in final_dict_DC[k1][k2].items():
                    for k4,v4 in final_dict_DC[k1][k2][k3].items():
                        for k5,v5 in final_dict_DC[k1][k2][k3][k4].items():
                            final_dict_DC[k1][k2][k3][k4][k5] = int(round(v5))

        for k1,v1 in final_dict_N.items():
            for k2,v2 in final_dict_N[k1].items():
                for k3,v3 in final_dict_N[k1][k2].items():
                    for k4,v4 in final_dict_N[k1][k2][k3].items():
                        for k5,v5 in final_dict_N[k1][k2][k3][k4].items():
                            final_dict_N[k1][k2][k3][k4][k5] = int(round(v5))

        return final_dict_DC, final_dict_N
        


    def st_cards_creator(self, rpc, yearly_trends_dict):
        st_cards ={}
        for year in range(2023,2039):
            st_cards[year] = {"DC":0,"BUY":0,"SELL":0,"MI":0}
        for cost_type,cost_type_dict in yearly_trends_dict.items():
            for year,cost_value in cost_type_dict.items():
                st_cards[year][cost_type] = int(round(cost_value))
        
        return st_cards


        
    

    