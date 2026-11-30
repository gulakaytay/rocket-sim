"""Uçuş sonuçlarının grafikleri. Hesap yapmaz, yalnızca FlightResult'ı çizer."""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # pencere açmadan dosyaya çiz
import matplotlib.pyplot as plt  # noqa: E402

from .physics import Phase  # noqa: E402
from .rocket import G0  # noqa: E402
from .simulate import FlightResult  # noqa: E402

# Renkler: tutarlı, renk körlüğüne uygun bir palet
BLUE, ORANGE, AQUA = "#2a78d6", "#eb6834", "#1baf7a"
INK, INK_2, MUTED, GRID, SURFACE = "#0b0b0b", "#52514e", "#898781", "#e1e0d9", "#fcfcfb"
PHASE_FILL = {Phase.DROGUE: "#fdf0e9", Phase.MAIN: "#e8f6f0"}

EVENT_LABELS = {
    "rail_exit": "Raydan\nayrılma",
    "burnout": "Yanma\nsonu",
    "apogee": "Tepe\nnoktası",
    "main_deploy": "Ana\nparaşüt",
    "landing": "İniş",
}

plt.rcParams.update({
    "figure.facecolor": SURFACE, "axes.facecolor": SURFACE, "savefig.facecolor": SURFACE,
    "font.family": ["Segoe UI", "DejaVu Sans"], "font.size": 10,
    "text.color": INK, "axes.labelcolor": INK_2, "xtick.color": MUTED, "ytick.color": MUTED,
    "axes.edgecolor": "#c3c2b7", "axes.spines.top": False, "axes.spines.right": False,
    "axes.titlesize": 11, "axes.titleweight": "bold", "axes.titlelocation": "left",
    "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.6,
})


def _mark_events(ax, flight: FlightResult, t_max: float, label: bool):
    for name, text in EVENT_LABELS.items():
        e = flight.events.get(name)
        if e is None or e.time > t_max:
            continue
        ax.axvline(e.time, color=MUTED, linewidth=1, linestyle="--", zorder=0)
        if label:
            ax.text(e.time, 1.02, text, transform=ax.get_xaxis_transform(),
                    ha="center", va="bottom", fontsize=8, color=INK_2)


def ascent_profile(flight: FlightResult, path: Path, t_max: float = 30.0) -> None:
    """Yükselişin ilk t_max saniyesi: irtifa, hız, ivme."""
    mask = flight.times <= t_max
    t = flight.times[mask]
    panels = [
        (flight.altitudes[mask], "İrtifa [m]", BLUE),
        (flight.velocities[mask], "Hız [m/s]", ORANGE),
        (flight.accelerations[mask] / G0, "İvme [g]", AQUA),
    ]
    fig, axes = plt.subplots(3, 1, figsize=(9, 8), sharex=True)
    for i, (ax, (y, ylabel, color)) in enumerate(zip(axes, panels)):
        ax.plot(t, y, color=color, linewidth=2)
        ax.set_ylabel(ylabel)
        _mark_events(ax, flight, t_max, label=(i == 0))

    ap = flight.apogee
    axes[0].annotate(f"{ap.altitude:,.0f} m".replace(",", "."), (ap.time, ap.altitude),
                     xytext=(-12, -18), textcoords="offset points", ha="right", color=INK, fontsize=9)
    peak = flight.velocities.argmax()
    axes[1].annotate(f"{flight.max_velocity:.0f} m/s (Mach {flight.max_mach:.2f})",
                     (flight.times[peak], flight.max_velocity), xytext=(8, 0),
                     textcoords="offset points", va="center", color=INK, fontsize=9)
    axes[2].axhline(0, color="#c3c2b7", linewidth=1)
    axes[-1].set_xlabel("Zaman [s]")
    axes[-1].set_xlim(0, t_max)
    fig.suptitle(f"Yükseliş: {flight.rocket.name}, {flight.launch_altitude:.0f} m rakım",
                 x=0.01, y=1.0, ha="left", fontweight="bold")
    fig.tight_layout()
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)


def full_flight(flight: FlightResult, path: Path) -> None:
    """Kalkıştan inişe tüm uçuş: irtifa ve hız, paraşüt evreleri bantlı."""
    t_end = flight.flight_time
    fig, axes = plt.subplots(2, 1, figsize=(9, 6), sharex=True)
    for ax, y, ylabel, color in [(axes[0], flight.altitudes, "İrtifa [m]", BLUE),
                                 (axes[1], flight.velocities, "Hız [m/s]", ORANGE)]:
        for phase, start, end in [(Phase.DROGUE, "apogee", "main_deploy"), (Phase.MAIN, "main_deploy", "landing")]:
            ax.axvspan(flight.events[start].time, flight.events[end].time, color=PHASE_FILL[phase], zorder=0, linewidth=0)
        ax.plot(flight.times, y, color=color, linewidth=2)
        ax.set_ylabel(ylabel)
    axes[1].axhline(0, color="#c3c2b7", linewidth=1)

    for phase, start, end in [(Phase.DROGUE, "apogee", "main_deploy"), (Phase.MAIN, "main_deploy", "landing")]:
        mid = (flight.events[start].time + flight.events[end].time) / 2
        axes[0].text(mid, 0.95, phase.value.capitalize(), transform=axes[0].get_xaxis_transform(),
                     ha="center", va="top", fontsize=9, color=INK_2)

    land = flight.events["landing"]
    axes[1].annotate(f"İniş {land.velocity:.1f} m/s", (land.time, land.velocity), xytext=(-8, -16),
                     textcoords="offset points", ha="right", color=INK, fontsize=9)
    axes[-1].set_xlabel("Zaman [s]")
    axes[-1].set_xlim(0, t_end * 1.01)
    apogee = f"{flight.apogee.altitude:,.0f}".replace(",", ".")
    fig.suptitle(f"Tüm uçuş: {t_end:.0f} s, tepe noktası {apogee} m",
                 x=0.01, y=1.0, ha="left", fontweight="bold")
    fig.tight_layout()
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
