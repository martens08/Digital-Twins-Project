"""Room model."""

def room_function(self, outside_temp: float) -> float:
        """
        Callable method to update the room temperature during the simulation."""
        # Calculate heat loss to the environment

        def euler_method(self,t_out):
            dTi = (1/(self.room_m*1000))*(self.heat_production_from_hp - self.room_h*self.room_A*(self.room_temperature-t_out))
            return dTi
        
        step = self.delta_t/3; start = 0

        while start < self.delta_t:
            dTi = euler_method(self, outside_temp)
            self.t_in = dTi*step + self.room_temperature #Eurler's Method

            dTi_2 = euler_method(self, outside_temp) 
            self.room_temperature = self.t_in + step*(dTi + dTi_2)/2 #trapezoidal

            start += step
        
        #heat_loss = (self.room_temp - outside_temp) / self.room_tr

        # Update room temperature using the discrete-time equation
        #self.room_temp += self.delta_t * (heat_production_from_hp - heat_loss) / self.room_tc
        return self.room_temperature