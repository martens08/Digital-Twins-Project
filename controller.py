"""Controller model."""


def controller_function(self, power_set_point_hp: float, voltage: float, 
                        temperature: float, controller_settings: dict, settings_configuration: dict
) -> float:
    
    config = settings_configuration
    """A simple controller for co-simulated coupled electric grid, heat pump, and building systems.
    
    The controller is used to adjust the power setpoint of the heat pump based boundary conditions.
    """
    # Boundary conditions
    #voltage_min = controller_settings['ControllerSettings']['boundary_conditions']['minimum_voltage']
    #voltage_max = controller_settings['ControllerSettings']['boundary_conditions']['maximum_voltage']
    #temp_min = controller_settings['ControllerSettings']['boundary_conditions']['minimum_temperature']
    #temp_max = controller_settings['ControllerSettings']['boundary_conditions']['maximum_temperature']

    voltage_min = 1 - config['InitializationSettings']['controller']['voltage_range']/100
    voltage_max = 1 + config['InitializationSettings']['controller']['voltage_range']/100

    temp_opt = config['InitializationSettings']['controller']['temperature_opt']
    temp_max = temp_opt + config['InitializationSettings']['controller']['temperature_range']
    temp_min = temp_opt + config['InitializationSettings']['controller']['temperature_range']

    ki = config['InitializationSettings']['controller']['ki']
    kp = config['InitializationSettings']['controller']['kp']
    delta_t = config['InitializationSettings']['time']['delta_t']
    max_power = config['InitializationSettings']['initial_conditions']['heat_pump']['max_power']
    
    p_adjust_step_size_voltage = controller_settings['ControllerSettings']['actions']['p_change_for_voltage']
    p_adjust_step_size_temp = controller_settings['ControllerSettings']['actions']['p_change_for_temperature']

    # Log current state of the system
    print(f"Current power setpoint of the heat pump: {power_set_point_hp}")
    print(f"Current grid voltage: {voltage}")
    print(f"Current temperature: {temperature}")

    e = temp_opt - temperature
    self.I = self.I + e * delta_t#integration
    set = kp * e + ki * self.I

    if set > 1:
        set = 1
    elif set < 0:
        set = 0

    # Temperature control: Turn on or off the heat pump based on temperature needs (when the voltage is within limits)
    if voltage_min <= voltage <= voltage_max:
        if temperature > temp_max:
            power_set_point_hp = set*max_power
            print("Temperature is too high, turn off the heat pump to cool down.")
        elif temperature < temp_min:
            power_set_point_hp = set*max_power
            print("Temperature is too low, turn on the heat pump to warm up.")

    # Voltage control: Turn on or off the heat pump based on voltage limits (Voltage control has higher priority when the temperature is low)
    elif voltage < voltage_min:
        power_set_point_hp = (1-(voltage_min-voltage)/(1-voltage_min))*set*max_power
        print(f"Voltage {voltage} too low, turn off the heat pump to correct voltage.")
    elif voltage > voltage_max:
        if temperature < temp_max:
            power_set_point_hp = (1+(voltage-voltage_max)/(voltage_max-1))*set*max_power
            print(f"Voltage {voltage} too high, turn on the heat pump to correct voltage.")
        else:
            power_set_point_hp = set*max_power
            print(f"Although the voltage {voltage} too high and we need to turn on the heat pump, but temperature {temperature} is too high, the heat pump has to be turned off.")
    else:
        print()

    if power_set_point_hp < 0:
        power_set_point_hp = 0
    elif power_set_point_hp > max_power:
        power_set_point_hp = max_power

    return power_set_point_hp