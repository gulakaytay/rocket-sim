"""Roketin hareket denklemi: belirli bir anda üzerine etki eden kuvvetler ve ivmesi.

Newton'un ikinci yasası:  a = (itki - sürükleme - ağırlık) / m

Durum vektörü y = [irtifa, hız]
    irtifa: fırlatma noktasına göre [m], yukarı pozitif
    hız:    [m/s], yukarı pozitif

Basitleştirmeler (bilerek):
  - Yerçekimi sabit (9.80665 m/s²). 3 km'de gerçek değer yalnızca %0.1 daha düşük.
  - Cd hıza göre değişmiyor (ses hızına yaklaşınca gerçekte artar).
  - Paraşüt açıkken gövdenin sürüklemesi de eklenir.
"""

from dataclasses import dataclass
from enum import Enum

import numpy as np

from .atmosphere import air_density
from .rocket import G0, Rocket


class Phase(Enum):
    ASCENT = "yükseliş"          # yalnızca gövde sürüklemesi
    DROGUE = "sürüklenme paraşütü"
    MAIN = "ana paraşüt"


@dataclass(frozen=True)
class Forces:
    thrust: float   # [N], yukarı
    drag: float     # [N], harekete ters (işaretli: + yukarı)
    gravity: float  # [N], aşağı (negatif)
    mass: float     # [kg]
    on_ground: bool

    @property
    def net(self) -> float:
        return 0.0 if self.on_ground else self.thrust + self.drag + self.gravity

    @property
    def acceleration(self) -> float:
        return self.net / self.mass

    @property
    def sensed_acceleration(self) -> float:
        """İvmeölçerin okuyacağı değer: yerçekimi hariç kuvvetler / kütle.

        İvmeölçer yerçekimini "hissetmez"; serbest düşüşte 0, rampada beklerken +g okur.
        """
        if self.on_ground:
            return G0
        return (self.thrust + self.drag) / self.mass


def drag_area(rocket: Rocket, phase: Phase) -> float:
    """O evredeki toplam Cd·A [m²]."""
    if phase is Phase.ASCENT:
        return rocket.drag_area
    chute = rocket.drogue if phase is Phase.DROGUE else rocket.main
    return rocket.drag_area + chute.drag_area


def forces(t: float, altitude: float, velocity: float, rocket: Rocket,
           phase: Phase, launch_altitude: float = 0.0) -> Forces:
    """t anında, verilen irtifa ve hızdaki kuvvetler."""
    mass = rocket.mass(t)
    thrust = rocket.motor.thrust(t)
    gravity = -mass * G0

    rho = air_density(launch_altitude + max(altitude, 0.0))
    # v·|v|: büyüklük v², işaret hızın işareti -> sürükleme her zaman harekete ters
    drag = -0.5 * rho * velocity * abs(velocity) * drag_area(rocket, phase)

    # Rampada/yerde duruyor ve itki ağırlığı yenemiyor: yer onu tutar, ivme 0
    on_ground = altitude <= 0.0 and velocity <= 0.0 and thrust + gravity <= 0.0

    return Forces(thrust=thrust, drag=drag, gravity=gravity, mass=mass, on_ground=on_ground)


def derivatives(t: float, y: np.ndarray, rocket: Rocket, phase: Phase,
                launch_altitude: float = 0.0) -> np.ndarray:
    """dy/dt = [hız, ivme]. Sayısal çözücü (RK4) bu fonksiyonu çağırır."""
    altitude, velocity = y
    f = forces(t, altitude, velocity, rocket, phase, launch_altitude)
    return np.array([velocity, f.acceleration])
