"""Referans roketi uçurur, sonuç tablosunu yazdırır ve grafikleri figures/ altına kaydeder.

Kullanım:
    python run.py
    python run.py --launch-altitude 0 --dt 0.001
"""

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))  # paketi kurmadan doğrudan çalıştırabilmek için

from rocketsim import plots  # noqa: E402
from rocketsim.presets import teknofest_reference  # noqa: E402
from rocketsim.rocket import G0  # noqa: E402
from rocketsim.simulate import simulate  # noqa: E402

EVENT_NAMES = {
    "liftoff": "Kalkış",
    "rail_exit": "Raydan ayrılma",
    "burnout": "Yanma sonu",
    "apogee": "Tepe noktası",
    "main_deploy": "Ana paraşüt",
    "landing": "İniş",
}


def main() -> None:
    parser = argparse.ArgumentParser(description="1 boyutlu roket uçuş simülasyonu")
    parser.add_argument("--launch-altitude", type=float, default=1000.0, help="fırlatma alanı rakımı [m]")
    parser.add_argument("--rail-length", type=float, default=5.0, help="fırlatma rayı uzunluğu [m]")
    parser.add_argument("--dt", type=float, default=0.01, help="adım boyu [s]")
    parser.add_argument("--no-plots", action="store_true", help="grafik çizme")
    args = parser.parse_args()

    rocket = teknofest_reference()
    flight = simulate(rocket, launch_altitude=args.launch_altitude, rail_length=args.rail_length, dt=args.dt)

    print(f"\n{rocket.name}")
    print(f"  Kalkış kütlesi {rocket.liftoff_mass:.2f} kg | itki/ağırlık {rocket.thrust_to_weight:.1f} | "
          f"fırlatma rakımı {args.launch_altitude:.0f} m\n")
    print(f"  {'Olay':<16}{'Zaman':>9}{'İrtifa':>10}{'Hız':>11}")
    for key, label in EVENT_NAMES.items():
        e = flight.events[key]
        print(f"  {label:<16}{e.time:>7.2f} s{e.altitude:>8.1f} m{e.velocity:>8.1f} m/s")
    print(f"\n  En yüksek hız   {flight.max_velocity:.1f} m/s (Mach {flight.max_mach:.2f})")
    print(f"  En yüksek ivme  {flight.max_acceleration / G0:.1f} g")
    if flight.max_mach > 0.8:
        print("  Not: Mach 0,8 üstünde sabit Cd varsayımı iyimser; gerçek tepe noktası biraz daha düşük olabilir.")

    if not args.no_plots:
        out = ROOT / "figures"
        out.mkdir(exist_ok=True)
        plots.ascent_profile(flight, out / "ascent.png")
        plots.full_flight(flight, out / "full_flight.png")
        print(f"\n  Grafikler: {out / 'ascent.png'}, {out / 'full_flight.png'}")


if __name__ == "__main__":
    main()
