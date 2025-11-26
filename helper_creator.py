import json
import csv
import requests
from io import StringIO

import json

import json
def set_default_values_to_zero(data):
    if isinstance(data, dict):
        return {key: set_default_values_to_zero(value) for key, value in data.items()}
    elif isinstance(data, list):
        return [set_default_values_to_zero(element) for element in data]
    else:
        return 0

def default_json_creator():
    json_data = ""
    with open(r'C:\Users\shari\OneDrive\Desktop\Shell Hackathon\Shell Development\Shell PKG\Output\1_1_output.json', 'r') as file:
        json_data = json.load(file)
    print(json_data)
    updated_json_data = set_default_values_to_zero(json_data)
    print(updated_json_data)
    
    with open(r'C:\Users\shari\OneDrive\Desktop\Shell Hackathon\Shell Development\Shell PKG\Output\default.json', 'w') as file:
        json.dump(updated_json_data, file, indent=4)



def dbucket_creator(db):
    int_db=int(db[-1])
    l=[]
    for i in range(1,int_db+1):
        l.append("D"+str(i))
    return l


def read_csv_from_url(json_params_obj) :
    url = json_params_obj.json_csv_url
    try:
        # Send a GET request to the URL
        response = requests.get(url)
        response.raise_for_status()  # Check for request errors

        # Use StringIO to handle the CSV data
        csv_data = StringIO(response.text)
        reader_obj = csv.reader(csv_data)
        data =[]
        for row in reader_obj:
            data.append(row)
        return data

    except requests.RequestException as e:
        print(f"An error occurred while fetching the CSV: {e}")
        return None
    except csv.Error as e:
        print(f"An error occurred while reading the CSV: {e}")
        return None

class mini_veh:
    def __init__(self,cost,range):
        self.cost = cost
        self.range = range
    
def cheapest_veh_model(vehicle_info_dict, lower_year, upper_year):
    sb_list = ["S1","S2","S3","S4"]
    db_list = ["D1","D2","D3","D4"]


    cheapest_vehicle_cost_dict = {}
    for year in range(lower_year,upper_year):
        for sb in sb_list:
            for db in db_list:
                cheapest_vehicle_cost_dict[(year,sb,db)] = mini_veh(10**10, 0)
    
    for dkey in cheapest_vehicle_cost_dict.keys():
        year = dkey[0]
        sb = dkey[1]
        db = dkey[2]

        for key,veh_class in vehicle_info_dict.items():
            dt = key[0]
            if dt!="BEV" and veh_class.sb == sb and db in dbucket_creator(veh_class.db) and year==veh_class.purchase_year:
                if veh_class.purchase_cost < cheapest_vehicle_cost_dict[dkey].cost:
                    cheapest_vehicle_cost_dict[dkey] = mini_veh(veh_class.purchase_cost, veh_class.range)
    return cheapest_vehicle_cost_dict

def jsonify_data(data):
    json_data = json.dumps(data, indent=4)
    return json_data

def save_pool_to_file(obj,optgap, file_params_obj):
    file_path = file_params_obj.output_json_path +"\\"+file_params_obj.user_id+"_"+file_params_obj.model_id+"_pool.json"
    combined_data = {
        'ObjectiveValue': json.loads(obj),
        'OptGap': json.loads(optgap),

    }
    
    with open(file_path, 'w') as file:
        json.dump(combined_data, file, indent=4)

def export_to_csv(save_sol, lower_year, upper_year, file_params_obj):
    v_buy_sols_dict = save_sol["BUY"]
    dc_sols_dict = save_sol["DC"]
    v_sell_sols_dict = save_sol["SELL"]
    nuse_sols_dict = save_sol["NUSE"]

    for k,v in v_buy_sols_dict.items():
        v_buy_sols_dict[k] = int(round(v))
    for k,v in v_sell_sols_dict.items():
        v_sell_sols_dict[k] = int(round(v))
    for k,v in dc_sols_dict.items():
        dc_sols_dict[k] = round(v)
    for k,v in nuse_sols_dict.items():
        nuse_sols_dict[k] = int(round(v))
    import math
    rows=[["Year","ID","Num_Vehicles","Type","Fuel","Distance_bucket","Distance_per_vehicle(km)"]]
    for year in range(lower_year,upper_year):
        for k,v in v_buy_sols_dict.items():
            if v>0 and k[2]==year:
                model=str(k[0])+"_"+str(k[1])+"_"+str(k[2])
                rows.append((year,model,v,"Buy","","",0))
        for k,v in dc_sols_dict.items():
            model=str(k[0])+"_"+str(k[1])+"_"+str(k[2])
            if v>0 and k[3]==year:
                nuse_key=list(k)
                nuse_key.pop()
                nuse_key.append("NUSE")
                nuse_key=tuple(nuse_key)
                rows.append((year,model,nuse_sols_dict[nuse_key],"Use",k[4],k[5],float(math.ceil(v/nuse_sols_dict[nuse_key]))))
        for k,v in v_sell_sols_dict.items():
            if v>0 and k[3]==year and year!=2038:
                model=str(k[0])+"_"+str(k[1])+"_"+str(k[2])
                rows.append((year,model,v,"Sell","","",0))
    with open(file_params_obj.output_json_path +"\\"+file_params_obj.user_id +"_"+file_params_obj.model_id+"_csv.csv","w",newline="") as csv_file:
        csvwriter = csv.writer(csv_file)
        csvwriter.writerows(rows)