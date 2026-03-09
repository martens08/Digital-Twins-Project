"""Room model."""
import numpy as np
import matplotlib.pyplot as plt

class RoomFunction:
    """A class to model the temperature of a room over time."""
    def __init__(self, settings_configuration: dict):
        """Initialize the Room with thermal properties and initial temperature."""
        config = settings_configuration

        # Store variables as class attributes to be tracked during the simulation
        self.delta_t = config['InitializationSettings']['time']['delta_t']
        self.room_temp = config['InitializationSettings']['initial_conditions']['room']['temperature']
        self.room_tc = config['InitializationSettings']['initial_conditions']['room']['thermal_capacitance']
        self.room_tr = config['InitializationSettings']['initial_conditions']['room']['thermal_resistance']
        self.room_A = config['InitializationSettings']['initial_conditions']['room']['A']
        self.room_h = config['InitializationSettings']['initial_conditions']['room']['h']
        self.room_m = config['InitializationSettings']['initial_conditions']['room']['m']


    def __call__(self, outside_temp: float, heat_production_from_hp: float) -> float:
        """
        Callable method to update the room temperature during the simulation."""
        # Calculate heat loss to the environment

        def euler_method(self,q,t_out):
            dTi = (1/(self.room_m*1000))*(q - self.room_h*self.room_A*(self.room_temp-t_out))
            return dTi
        
        dTi = euler_method(self,heat_production_from_hp, outside_temp)
        self.t_in = dTi*self.delta_t + self.room_temp #Eurler's Method

        dTi_2 = euler_method(self,heat_production_from_hp, outside_temp) 
        self.room_temp = self.t_in + self.delta_t*(dTi + dTi_2)/2 #trapezoidal
        
        #heat_loss = (self.room_temp - outside_temp) / self.room_tr

        # Update room temperature using the discrete-time equation
        #self.room_temp += self.delta_t * (heat_production_from_hp - heat_loss) / self.room_tc
        return self.room_temp