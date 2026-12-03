"""the person whose eyes we are simulating. every branch reads from this."""
from dataclasses import dataclass


@dataclass
class Observer:
    age: float = 28.58            # years. 28.58 = watson & yellott reference age (pupil formula)
    eyes: int = 2                 # 1 = monocular, 2 = binocular viewing
    iris_pigment: float = 0.5     # cie glare factor p: 0 dark, 0.5 brown, 1.0 blue-green
    field_deg: float = 60.0       # diameter of the adapting field in degrees (phone fov ~ 60-80)
    observer_factor_F: float = 1.4  # crumey limiting-magnitude observer factor (1.4 keen .. 2.4 casual)
    minutes_in_dark: float = 0.0  # time since the person left bright light

    @property
    def field_area_deg2(self) -> float:
        import math
        return math.pi * (self.field_deg / 2.0) ** 2
