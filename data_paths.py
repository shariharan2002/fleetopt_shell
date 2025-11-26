import itertools
import csv
from helper_creator import *
def get_data(json_params_obj):
    def read_csv(file_path):
        csv_data=[]
        with open(file_path, mode='r') as file:
            readerdata = csv.reader(file)
            for row in readerdata:
                csv_data.append(row)
                
        return csv_data
    
    ## BASE PATH --
    
    base_path =r"C:\Users\shari\OneDrive\Desktop\MISC UNCLASSIFIED DOCS\Shell Hackathon\Shell Development\Shell PKG\Data\dataset"
    celimits_path = base_path+"\\"+"carbon_emissions.csv"
    demand_path = base_path+"\\"+"demand.csv"
    fuel_path = base_path+"\\"+"fuels.csv"
    vehicles_path = base_path+"\\"+"vehicles.csv"
    vehicles_fuels_path = base_path+"\\"+"vehicles_fuels.csv"


    CELimits=read_csv(celimits_path)
    CELimits=CELimits[1:]

    for i in range(len(CELimits)):
        CELimits[i][0]=int(CELimits[i][0])
        CELimits[i][1]=int(CELimits[i][1])
        
    CELimits_dict={}
    for year,celimit in CELimits:
        CELimits_dict[year]=celimit
    
    cost_profiles_path = base_path+"\\"+"cost_profiles.csv"
    cost_profiles_data=read_csv(cost_profiles_path)
    cost_profiles_data=cost_profiles_data[1:]

    resale_dict={}
    insurance_dict={}
    maintenance_dict={}

    for i in range(len(cost_profiles_data)):
        cost_profiles_data[i][0]=int(cost_profiles_data[i][0])
        cost_profiles_data[i][1]=int(cost_profiles_data[i][1])
        cost_profiles_data[i][2]=int(cost_profiles_data[i][2])
        cost_profiles_data[i][3]=int(cost_profiles_data[i][3])
        
    for yr,resale_val,insurance_val,maintenance_val in cost_profiles_data:
        resale_dict[yr]=resale_val
        insurance_dict[yr]=insurance_val
        maintenance_dict[yr]=maintenance_val
    


    demand_data=read_csv(demand_path)
    # demand_data = read_csv_from_url(json_params_obj)
    demand_data=demand_data[1:]
    size_types=['S1','S2','S3','S4']
    distance_types=['D1','D2','D3','D4']
    years=list(range(2023,2038+1))
    combinations_yr_s_d=list(itertools.product(years,size_types,distance_types))
    demand_dict={}
    for y_s_d in combinations_yr_s_d:
        demand_dict[y_s_d]=0
    for row in demand_data:
        demand_dict[(int(row[0]),row[1],row[2])]=int(row[3])
    
    

    fuel_data=read_csv(fuel_path)
    fuel_data=fuel_data[1:]
    fuels=['B20','BioLNG','Electricity','HVO','LNG']
    years=list(range(2023,2038+1))
    combinations_yr_fuel=list(itertools.product(years,fuels))
    fuels_dict={}
    for y_f in combinations_yr_fuel:
        fuels_dict[y_f]=0
    for row in fuel_data:
        fuels_dict[(int(row[1]),row[0])]=(float(row[2]),float(row[3]),int(row[4]))

    
    vehicles_data=read_csv(vehicles_path)
    vehicles_data=vehicles_data[1:]
    vehicles_dict={}
    for row in vehicles_data:
        vehicles_dict[row[0]]=(row[2],row[6],row[1],int(row[3]),int(row[4]),int(row[5]))
    
    
    vehicles_fuels_data=read_csv(vehicles_fuels_path)
    vehicles_fuels_data=vehicles_fuels_data[1:]
    vehicles_fuels_dict={}
    for model in vehicles_dict.keys():
        vehicles_fuels_dict[model]=[]
    for row in vehicles_fuels_data:
        vehicles_fuels_dict[row[0]].append((row[1],float(row[2])))
    return CELimits_dict, maintenance_dict, insurance_dict, resale_dict, demand_dict, fuels_dict, vehicles_dict, vehicles_fuels_dict, combinations_yr_s_d
