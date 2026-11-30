"""Roketin motor dışındaki özellikleri: gövde, sürükleme ve paraşütler.

Roket bir motor taşır; toplam kütle = roketin kendi kütlesi + motorun o anki kütlesi.
İki aşamalı kurtarma sistemi:
  1. Tepe noktasında küçük sürüklenme (drogue) paraşütü: hızlı ama kontrollü iniş
  2. Belirli bir irtifada büyük ana paraşüt: yumuşak iniş
"""

import math
from dataclasses import dataclass

from .motor import Motor

G0 = 9.80665  # [m/s²]


@dataclass(frozen=True)
class Parachute:
    name: str
    diameter: float  # açık kanopi çapı [m]
    cd: float        # sürükleme katsayısı (kanopi alanına göre)

    @property
    def area(self) -> float:
        return math.pi * (self.diameter / 2) ** 2

    @property
    def drag_area(self) -> float:
        """Cd · A [m²]: sürüklemeyi belirleyen tek sayı."""
        return self.cd * self.area


@dataclass(frozen=True)
class Rocket:
    name: str
    diameter: float     # gövde dış çapı [m]
    dry_mass: float     # motor hariç kütle [kg]
    cd: float           # gövdenin sürükleme katsayısı (sabit kabul)
    motor: Motor
    drogue: Parachute
    main: Parachute
    main_deploy_altitude: float  # ana paraşütün açıldığı irtifa, fırlatma noktasına göre [m]

    @property
    def reference_area(self) -> float:
        """Gövdenin kesit alanı [m²]; Cd bu alana göre tanımlıdır."""
        return math.pi * (self.diameter / 2) ** 2

    @property
    def drag_area(self) -> float:
        return self.cd * self.reference_area

    def mass(self, t: float) -> float:
        """t anındaki toplam kütle [kg]."""
        return self.dry_mass + self.motor.mass(t)

    @property
    def liftoff_mass(self) -> float:
        return self.mass(0.0)

    @property
    def burnout_mass(self) -> float:
        return self.mass(self.motor.burn_time)

    @property
    def thrust_to_weight(self) -> float:
        """Ortalama itki / kalkış ağırlığı. Güvenli kalkış için genelde > 5 önerilir."""
        average_thrust = self.motor.total_impulse / self.motor.burn_time
        return average_thrust / (self.liftoff_mass * G0)
