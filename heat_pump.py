"""Heat pump model."""


def heat_pump_function(power_setpoint: float, n, Th, Tc: float) -> float:
    """A simple function to model the heat pump."""
    COP = n*(Th+235)/(Th-Tc) #COP formula
    heat_production = COP * power_setpoint  # Heat production as a function of power setpoint
    return heat_production