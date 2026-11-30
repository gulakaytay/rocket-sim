"""Uçuş simülasyonu: rampadan inişe kadar adım adım ilerleyen ana döngü.

Her adımda:
  1. Çözücü (RK4) durumu dt saniye ilerletir: [irtifa, hız]
  2. Olaylar kontrol edilir: kalkış, raydan ayrılma, yanma sonu, tepe noktası,
     ana paraşüt, iniş
  3. Olay uçuş evresini değiştiriyorsa (paraşüt açılması) sonraki adımlar yeni
     sürüklemeyle hesaplanır

Olay anları iki adım arasında doğrusal interpolasyonla bulunur; böylece
zamanları dt'den (0.01 s) daha hassas raporlanır.
"""

from dataclasses import dataclass, field

import numpy as np

from .atmosphere import speed_of_sound
from .integrator import rk4_step
from .physics import Phase, derivatives, forces
from .rocket import Rocket


@dataclass(frozen=True)
class FlightEvent:
    name: str
    time: float      # [s]
    altitude: float  # fırlatma noktasına göre [m]
    velocity: float  # [m/s]


@dataclass
class FlightResult:
    rocket: Rocket
    launch_altitude: float
    times: np.ndarray = field(repr=False)
    altitudes: np.ndarray = field(repr=False)
    velocities: np.ndarray = field(repr=False)
    accelerations: np.ndarray = field(repr=False)
    sensed_accelerations: np.ndarray = field(repr=False)  # ivmeölçerin göreceği
    machs: np.ndarray = field(repr=False)
    phases: list[Phase] = field(repr=False)
    events: dict[str, FlightEvent]

    @property
    def apogee(self) -> FlightEvent:
        return self.events["apogee"]

    @property
    def max_velocity(self) -> float:
        return float(self.velocities.max())

    @property
    def max_mach(self) -> float:
        return float(self.machs.max())

    @property
    def max_acceleration(self) -> float:
        return float(self.accelerations.max())

    @property
    def flight_time(self) -> float:
        return self.events["landing"].time


def _crossing(t0, y0, t1, y1, value_index, target) -> tuple[float, np.ndarray]:
    """İki adım arasında y[value_index] hedefi geçtiğinde zamanı ve durumu interpolasyonla bulur."""
    a, b = y0[value_index], y1[value_index]
    frac = 0.0 if a == b else (target - a) / (b - a)
    return t0 + frac * (t1 - t0), y0 + frac * (y1 - y0)


def _at_time(t0, y0, t1, y1, target_t) -> tuple[float, np.ndarray]:
    """İki adım arasında belirli bir andaki durumu interpolasyonla bulur."""
    frac = (target_t - t0) / (t1 - t0)
    return target_t, y0 + frac * (y1 - y0)


def simulate(rocket: Rocket, launch_altitude: float = 1000.0, rail_length: float = 5.0,
             dt: float = 0.01, max_time: float = 900.0, step=rk4_step) -> FlightResult:
    """Roketi rampadan yere inişe kadar uçurur."""
    t, y, phase = 0.0, np.array([0.0, 0.0]), Phase.ASCENT
    events: dict[str, FlightEvent] = {}
    rows = []

    def record(t, y, phase):
        f = forces(t, y[0], y[1], rocket, phase, launch_altitude)
        mach = abs(y[1]) / speed_of_sound(launch_altitude + max(y[0], 0.0))
        rows.append((t, y[0], y[1], f.acceleration, f.sensed_acceleration, mach, phase))

    def add_event(name, t, y):
        events[name] = FlightEvent(name, float(t), float(y[0]), float(y[1]))

    record(t, y, phase)
    while "landing" not in events:
        if t > max_time:
            raise RuntimeError(f"{max_time} s içinde iniş olmadı; parametreleri kontrol et")

        def f(t_, y_):
            return derivatives(t_, y_, rocket, phase, launch_altitude)

        y_new = step(f, t, y, dt)
        t_new = t + dt

        if "liftoff" not in events:
            # Kalkışı hızdan anla: bazı çözücüler (Euler) ilk adımda konumu değil yalnız hızı değiştirir
            if y_new[1] > 0.0:
                add_event("liftoff", t, y)
            else:
                y_new = np.array([0.0, 0.0])  # hâlâ rampada

        if "liftoff" in events and "rail_exit" not in events and y_new[0] >= rail_length:
            add_event("rail_exit", *_crossing(t, y, t_new, y_new, 0, rail_length))

        if "burnout" not in events and t_new >= rocket.motor.burn_time:
            add_event("burnout", *_at_time(t, y, t_new, y_new, rocket.motor.burn_time))

        if phase is Phase.ASCENT and "burnout" in events and y[1] > 0.0 >= y_new[1]:
            add_event("apogee", *_crossing(t, y, t_new, y_new, 1, 0.0))
            phase = Phase.DROGUE

        if phase is Phase.DROGUE and y_new[0] <= rocket.main_deploy_altitude:
            add_event("main_deploy", *_crossing(t, y, t_new, y_new, 0, rocket.main_deploy_altitude))
            phase = Phase.MAIN

        if "apogee" in events and y_new[0] <= 0.0:
            t_land, y_land = _crossing(t, y, t_new, y_new, 0, 0.0)
            add_event("landing", t_land, y_land)
            t_new, y_new = t_land, y_land

        t, y = t_new, y_new
        record(t, y, phase)

    times, alts, vels, accs, sensed, machs, phases = zip(*rows)
    return FlightResult(
        rocket=rocket, launch_altitude=launch_altitude,
        times=np.array(times), altitudes=np.array(alts), velocities=np.array(vels),
        accelerations=np.array(accs), sensed_accelerations=np.array(sensed), machs=np.array(machs),
        phases=list(phases), events=events,
    )
