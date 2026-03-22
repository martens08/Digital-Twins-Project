"""Controller model."""


def controller_function(self, voltage: float,                  
) -> float:
    """A simple controller for co-simulated coupled electric grid, heat pump, and building systems.
    
    The controller is used to adjust the power setpoint of the heat pump based boundary conditions.
    """
    # Log current state of the system
    print(f"Current power setpoint of the heat pump: {self.hp_power_setpoint}")
    print(f"Current grid voltage: {voltage}")
    print(f"Current temperature: {self.room_temperature}")

    e = self.temp_opt - self.room_temperature
    self.I = self.I + e * self.delta_t#integration
    set = self.kp * e + self.ki * self.I

    if set > 1:
        set = 1
    elif set < 0:
        set = 0

    # Temperature control: Turn on or off the heat pump based on temperature needs (when the voltage is within limits)
    if self.voltage_min <= voltage <= self.voltage_max:
        if self.room_temperature > self.temp_max:
            self.hp_power_setpoint = set*self.max_power
            print("Temperature is too high, turn off the heat pump to cool down.")
        elif self.room_temperature < self.temp_min:
            self.hp_power_setpoint = set*self.max_power
            print("Temperature is too low, turn on the heat pump to warm up.")

    # Voltage control: Turn on or off the heat pump based on voltage limits (Voltage control has higher priority when the temperature is low)
    elif voltage < self.voltage_min:
        self.hp_power_setpoint = (1-(self.voltage_min-voltage)/(1-self.voltage_min))*set*self.max_power
        print(f"Voltage {voltage} too low, turn off the heat pump to correct voltage.")
    elif voltage > self.voltage_max:
        if self.room_temperature < self.temp_max:
            self.hp_power_setpoint = (1+(voltage-self.voltage_max)/(self.voltage_max-1))*set*self.max_power
            print(f"Voltage {voltage} too high, turn on the heat pump to correct voltage.")
        else:
            self.hp_power_setpoint = set*self.max_power
            print(f"Although the voltage {voltage} too high and we need to turn on the heat pump, but temperature {self.room_temperature} is too high, the heat pump has to be turned off.")
    else:
        print()

    if self.hp_power_setpoint < 0:
        self.hp_power_setpoint = 0
    elif self.hp_power_setpoint > self.max_power:
        self.hp_power_setpoint = self.max_power

    #return self.hp_power_setpoint