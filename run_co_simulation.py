"""Run the co-simulation."""

from controller import controller_function
from cosim_framework import Manager, Model, House
from grid import electric_grid_function
from heat_pump import heat_pump_function
from load_configurations import load_configurations
from room import room_function


# 1. Load configurations from the 'configurations' folder, simulation file and houses (10)
configurations_folder_path = './configurations'
config_sim, config_houses = load_configurations(configurations_folder_path) 

smart_buses = config_sim['InitializationSettings']['smart_buses']
smart_costumers = []; smart_houses_config = []

#2. Store configuration of each house + smart buses
for id, config in config_houses.items(): 
    config['InitializationSettings']['bus'] = smart_buses[id-1]
    smart_costumers.append(f'Customer_{smart_buses[id-1]}')
    # value['InitializationSettings']['initial_conditions']['battery']  =   assign here battery capacity

    smart_houses_config.append(config)

# 3. Create model instances by wrapping the functions with the Model class 
electric_grid_model = Model(electric_grid_function)
heat_pump_model = Model(heat_pump_function)
room_model = Model(room_function)
controller_model = Model(controller_function)
models = [electric_grid_model, heat_pump_model, room_model, controller_model]


# 4. Create dictionary of smart_houses tihe the House Class
smart_houses = {} #final dictionary with all smart houses defined
for house_config in smart_houses_config:
    smart_houses[f'Customer_{house_config['InitializationSettings']['bus']}'] = House(models, house_config)


# 4. Run co-simulation with the given configurations
manager = Manager(smart_houses, config_sim, smart_costumers, models)
manager.run_simulation()

