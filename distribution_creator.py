import numpy as np
from scipy.stats import poisson
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from scipy.stats import gamma, weibull_min, expon, beta

def generate_scenarios_fuel_cost(fuel_cost_dict,json_params_obj):
    for k,v in fuel_cost_dict.items():
        fuel_cost_dict[k] = (v[0], generate_scenarios_per_fuel_cost_value(v[1])[json_params_obj.json_cost_distribution], v[2])
    return fuel_cost_dict
def generate_scenarios_per_fuel_cost_value(fuel_cost_value):

    # Set the seed for reproducibility
    np.random.seed(42)

    # Single annual fuel cost value
    fuel_cost = fuel_cost_value

    # Assumed standard deviation (10% of the mean) for normal and log-normal distributions
    std_dev = 0.10 * fuel_cost

    # Parameters for other distributions
    gamma_shape = 2  # Assumed shape parameter for gamma distribution
    weibull_shape = 1.5  # Assumed shape parameter for Weibull distribution
    exponential_scale = fuel_cost / 2  # Assumed scale parameter for exponential distribution
    beta_alpha = 2  # Assumed alpha parameter for beta distribution
    beta_beta = 5  # Assumed beta parameter for beta distribution

    # Normalize fuel cost for beta distribution
    beta_cost = (fuel_cost - 0) / (2 * fuel_cost)

    # Generate samples
    samples = {
        "normal": np.random.normal(loc=fuel_cost, scale=std_dev, size=100),
        "lognormal": np.random.lognormal(mean=np.log(fuel_cost) - 0.5 * (std_dev / fuel_cost) ** 2, sigma=std_dev / fuel_cost, size=100),
        "gamma": np.random.gamma(shape=gamma_shape, scale=fuel_cost / gamma_shape, size=100),
        "weibull": weibull_min.rvs(c=weibull_shape, scale=fuel_cost, size=100),
        "exponential": np.random.exponential(scale=exponential_scale, size=100),
        "beta": beta.rvs(a=beta_alpha, b=beta_beta, size=100) * 2 * fuel_cost,  # Scaling beta to match the range of fuel costs
    }

    # Calculate the mean and the difference from the actual fuel cost value
    mean_value_dict = {}
    for dist, sample in samples.items():
        mean_value = np.mean(sample)
        mean_value_dict[dist] = mean_value
    
    return mean_value_dict


def generate_scenarios_demand(demand_dict, json_params_obj):
    uncertainty_demand_dict = {}
    for k,v in demand_dict.items():
        uncertainty_demand_dict[k] = generate_scenarios_per_demand_value(v)[json_params_obj.json_demand_distribution]
    return uncertainty_demand_dict

def generate_scenarios_per_demand_value(demand_value):
    # Set the seed for reproducibility
    np.random.seed(42)

    # Single annual demand value
    demand = demand_value

    # Assumed standard deviation (10% of the mean) for normal and log-normal distributions
    std_dev = 0.10 * demand

    # Parameters for other distributions
    poisson_lambda = demand  # Lambda parameter for Poisson distribution
    exponential_scale = demand / 2  # Assumed scale parameter for exponential distribution

    # Generate samples
    samples = {
        "normal": np.random.normal(loc=demand, scale=std_dev, size=100), 
        "lognormal":  np.random.lognormal(mean=np.log(demand) - 0.5 * (std_dev / demand * 1.5 ) ** 2, sigma=std_dev / demand * 1.5 , size=100),
        "poisson": np.random.poisson(lam=poisson_lambda, size=100),
        "exponential": np.random.exponential(scale=exponential_scale, size=100),
    }

    # Calculate the sum of the values for each distribution
    sum_values = {dist: np.mean(sample) for dist, sample in samples.items()}
    
    return sum_values

