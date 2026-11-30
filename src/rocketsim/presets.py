"""Hazır roket tanımları. Değerleri değiştirerek farklı roketler deneyebilirsin."""

from pathlib import Path

from .motor import load_eng
from .rocket import Parachute, Rocket

MOTORS = Path(__file__).resolve().parents[2] / "data" / "motors"


def teknofest_reference() -> Rocket:
    """Teknofest ölçeğinde referans roket: 140 mm gövde, Cesaroni L1115 motor.

    Paraşütler iniş hızından geriye doğru boyutlandırıldı (iniş kütlesi ~12 kg):
      sürüklenme ~25 m/s  -> Cd·A ≈ 0,34 m²  -> 0,6 m, Cd 1,5
      ana        ~6 m/s   -> Cd·A ≈ 5,5 m²   -> 1,8 m, Cd 2,2
    """
    return Rocket(
        name="Teknofest referans (L1115)",
        diameter=0.140,
        dry_mass=10.0,
        cd=0.45,
        motor=load_eng(MOTORS / "Cesaroni_L1115.eng"),
        drogue=Parachute("Sürüklenme", diameter=0.6, cd=1.5),
        main=Parachute("Ana", diameter=1.8, cd=2.2),
        main_deploy_altitude=500.0,
    )
