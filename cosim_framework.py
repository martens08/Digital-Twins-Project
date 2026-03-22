"""Co-simulation framework module. Contains Model and Manager classes for running the co-simulation."""
import matplotlib.pyplot as plt
import pandas as pd
import numpy as np
import random


class Model:
    """Wrapper class for modeling any physical process (e.g. power flow, heat production, etc.)."""
    
    def __init__(self, process_model):
        """Takes in the model of a physical process as a function or callable class."""
        if not callable(process_model):
            raise ValueError("The process must be a function or callable class.")
        self.process_model = process_model

    def calculate(self, *args) -> float:
        """Call the process function to perform calculations on an arbitrary number of inputs."""
        return self.process_model(*args)

class House:
    def __init__(self, models: list[Model], configs):#assign parameters of the house from configuration file
        self.heat_pump = models[1]  # Second model is the heat pump
        self.room = models[2]  # Third model is the room
        self.controller = models[-1]  # Last model is the controller
        self.settings_configuration = configs #configurations divided in simultaion and houses (here only houses)
        

    def set_values(self, start, end, delta_t): #assign all parameters
        # Smart consumer
        self.hp_power_setpoint = self.settings_configuration['InitializationSettings']['initial_conditions']['heat_pump']['power_set_point']
        self.room_temperature = self.settings_configuration['InitializationSettings']['initial_conditions']['room']['temperature']
        self.bus = self.settings_configuration['InitializationSettings']['bus']

        #Controller settings
        self.voltage_min = 1 - self.settings_configuration['InitializationSettings']['controller']['voltage_range']/100
        self.voltage_max = 1 + self.settings_configuration['InitializationSettings']['controller']['voltage_range']/100

        self.temp_opt = self.settings_configuration['InitializationSettings']['controller']['temperature_opt']
        self.temp_max = self.temp_opt + self.settings_configuration['InitializationSettings']['controller']['temperature_range']
        self.temp_min = self.temp_opt + self.settings_configuration['InitializationSettings']['controller']['temperature_range']

        self.ki = self.settings_configuration['InitializationSettings']['controller']['ki']
        self.kp = self.settings_configuration['InitializationSettings']['controller']['kp']
        self.delta_t = delta_t
        self.max_power = self.settings_configuration['InitializationSettings']['initial_conditions']['heat_pump']['max_power']
        self.I = 0

        #Room
        self.room_A = self.settings_configuration['InitializationSettings']['initial_conditions']['room']['A']
        self.room_h = self.settings_configuration['InitializationSettings']['initial_conditions']['room']['h']
        self.room_m = self.settings_configuration['InitializationSettings']['initial_conditions']['room']['m']

        #Heat Pump
        self.n = self.settings_configuration['InitializationSettings']['initial_conditions']['heat_pump']['n']
        self.Th = self.settings_configuration['InitializationSettings']['initial_conditions']['heat_pump']['Th']

        #Data storage
        self.times = []
        self.smart_consumer_power_setpoint_over_time = []
        self.smart_consumer_voltage_over_time = []
        self.heat_pump_heat_output_over_time = []
        self.temperature_over_time = []

        self.start_time = start
        self.end_time = end

        #print start point for every smart house
        print("===============================================================")
        print(f"Starting simulation at time {self.start_time}, ending at {self.end_time}, with time step delta_t: {self.delta_t}\n")
        print(f"House at bus {self.bus} Initial heat pump power_setpoint [W]: {self.hp_power_setpoint}\nInitial heat pump temperature [°C]: {self.room_temperature}\n")
        print("===============================================================")

    def run_house_1(self, out_temp): #First part of house model: heat pump, room, battery (output to grid)
        self.heat_production_from_hp = self.heat_pump.calculate(self.hp_power_setpoint, self.n, self.Th, out_temp)
        self.room_temperature = self.room.calculate(self, out_temp)

        return self.heat_production_from_hp

    def run_house_2(self, smart_consumer_voltage,time_clock): #Second par of house  model: controller (input from grid)
        self.controller.calculate(self, smart_consumer_voltage)

        print("-----------------------------------------------------------")
        print(f"New power setpoint: {self.hp_power_setpoint}")
        print("===========================================================")

        self.times.append(time_clock) #store data
        self.smart_consumer_power_setpoint_over_time.append(self.hp_power_setpoint)
        self.smart_consumer_voltage_over_time.append(smart_consumer_voltage)
        self.heat_pump_heat_output_over_time.append(self.heat_production_from_hp)
        self.temperature_over_time.append(self.room_temperature)

    def plot_results(self): #plot and save results of the house
        plt.style.use('ggplot')
        _, axs = plt.subplots(2, 2, figsize=(12, 8))
        plots = [
            (axs[0, 0], self.times, self.smart_consumer_voltage_over_time, "Voltage Over Time", "Time [min]", "Voltage [V]", 'blue'),
            (axs[0, 1], self.times, self.temperature_over_time, "Temperature Over Time", "Time [min]", "Temperature [°C]", 'red'),
            (axs[1, 0], self.times, self.smart_consumer_power_setpoint_over_time, "Heat Pump Power Setpoint Over Time", "Time [min]", "Power Setpoint [W]", 'green'),
            (axs[1, 1], self.times, self.heat_pump_heat_output_over_time, "Heat Production Over Time", "Time [min]", "Heat Production [W]", 'orange'),
        ]

        for ax, x, y, title, xlabel, ylabel, color in plots:
            ax.plot(x, y, color=color)
            ax.set_title(title, color='black')
            ax.set_xlabel(xlabel, color='black')
            ax.set_ylabel(ylabel, color='black')
            ax.tick_params(axis='x', colors='black')
            ax.tick_params(axis='y', colors='black')

        plt.tight_layout()
        plt.savefig(f"results_bus{self.bus}.png")

    

class Manager:
    """The orchestrator manager for managing the data exchanged between the coupled models.
    
    NOTE: Currently, it is hardcoded to work with a particular sequence of execution of the coupled
    models as define in run_co_simulation.py.
    """
    
    def __init__(self, smart_houses, settings_configuration: dict,smart_consumers, models: list[Model]):
        self.settings_configuration = settings_configuration #only general simulation configurations (times, out temp...)
        self.smart_consumers = smart_consumers
        self.smart_houses = smart_houses
        self.electric_grid = models[0]  # First model is the electric grid

    def run_simulation(self):
        # Extract the relevant simulation parameters from the configuration
        config = self.settings_configuration
        start_time = config['InitializationSettings']['time']['start_time']
        end_time = config['InitializationSettings']['time']['end_time']
        delta_t = config['InitializationSettings']['time']['delta_t']
        outside_temp_mean = config['InitializationSettings']['temperature']['outside_temperature_mean']
        outside_temp_dif = config['InitializationSettings']['temperature']['outside_temperature_dif']

        #Outside temperature generation
        max = outside_temp_dif + outside_temp_mean; time = list(range(0,(end_time)*60,delta_t*60))
        out_temp = [outside_temp_mean + (max - outside_temp_mean) * np.sin(2 * 3.14159 * (t/86400) - 2) for t in time]

        # Grid line data
        grid_topology = pd.read_csv(config['InitializationSettings']['grid_topology'])

        # Passive consumers
        passive_consumer_power_setpoints = pd.read_csv(
            config['InitializationSettings']['passive_consumers_power_setpoints'], index_col="date", parse_dates=True,
        )
        # PV generation of each bus
        pv_generation = pd.read_csv(
            config['InitializationSettings']['pv_generation'], index_col="date", parse_dates=True,
        )

        #Assign generation to buses randomly (n_pv = number of total buses with PV)
        all_customers = list(passive_consumer_power_setpoints.columns)
        n_pv = config['InitializationSettings']['number_pv']; random.seed(42)
        pv_customers = random.sample(all_customers, n_pv)

        #Create new data frame combining consumption and generation of defined buses
        consumer_power_setpoints_pv = pd.DataFrame()
        for col in passive_consumer_power_setpoints.columns:
            if col in pv_customers:
                consumer_power_setpoints_pv[col] = passive_consumer_power_setpoints[col] - pv_generation[col]
            else:
                consumer_power_setpoints_pv[col] = passive_consumer_power_setpoints[col]
                

        #to use combined file
        #consumer_power_setpoints_pv = pd.read_csv(config['InitializationSettings']['combined']
        #                                          , index_col="snapshots", parse_dates=True,)
      

        #Set configurations of all houses
        for house in self.smart_houses.values():
            house.set_values(start_time, end_time, delta_t)

        # Initialize dict to store all houses power setpoint to introduce to grid model
        hp_power_setpoints = {}

        time_steps = int((end_time - start_time) / delta_t)
    
        for time_step in range(time_steps):
            time_clock = start_time + time_step * delta_t

            # Map time step to the corresponding index in the power setpoint dataframe
            corresponding_time_in_dataframe = consumer_power_setpoints_pv.index[time_step]
            print(f"Time step {corresponding_time_in_dataframe} | Simulation time clock: {time_clock:.2f}")

            #Run first part of house model --> output power setpoint (input of grid)
            for house_id, house in self.smart_houses.items(): 
                hp_power_setpoints[house_id] = house.run_house_1(out_temp[time_step]) #run heat pump and room models of each house

            #exchange of info houses with grid (setpoints, bus voltages)
            all_consumer_voltages = self.electric_grid.calculate(
                consumer_power_setpoints_pv, hp_power_setpoints, grid_topology, corresponding_time_in_dataframe, self.smart_consumers
            )#add last name of smart consumer
            smart_consumer_voltage = all_consumer_voltages["smart_consumers"]
            
            #Run second part of house model (controller), having bus voltages as input
            for house_id, house in self.smart_houses.items():
                house.run_house_2(smart_consumer_voltage[house_id], time_clock)#run controller model of each house to with new voltages
            
        #Plot and save results for each bus
        for house in self.smart_houses.values():
            house.plot_results()
            



    
