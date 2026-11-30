"""Uluslararası Standart Atmosfer (ISA), troposfer katmanı (0-11 km).

Hava yükseldikçe soğur, basıncı ve yoğunluğu düşer. Sürükleme kuvveti hava
yoğunluğuyla orantılı olduğu için roket yükseldikçe daha az frenlenir.

Tüm irtifalar deniz seviyesine göredir (metre). Fırlatma alanının yüksekliği
simülasyonda ayrıca eklenir.
"""

from dataclasses import dataclass

# ISA deniz seviyesi sabitleri
T0 = 288.15        # sıcaklık [K] (15 °C)
P0 = 101_325.0     # basınç [Pa]
LAPSE_RATE = 0.0065  # sıcaklık düşüş hızı [K/m] (her 1 km'de 6.5 °C)
R_AIR = 287.05     # kuru hava gaz sabiti [J/(kg·K)]
G0 = 9.80665       # standart yerçekimi ivmesi [m/s²]

TROPOPAUSE = 11_000.0  # modelin geçerli olduğu üst sınır [m]

# Basınç formülündeki üs: g0 / (R · L) ≈ 5.256
_PRESSURE_EXPONENT = G0 / (R_AIR * LAPSE_RATE)


@dataclass(frozen=True)
class AtmosphereState:
    temperature: float  # [K]
    pressure: float     # [Pa]
    density: float      # [kg/m³]


def atmosphere(altitude: float) -> AtmosphereState:
    """Deniz seviyesine göre verilen irtifadaki sıcaklık, basınç ve yoğunluk."""
    if not 0.0 <= altitude <= TROPOPAUSE:
        raise ValueError(
            f"İrtifa {altitude:.0f} m: model yalnızca 0-{TROPOPAUSE:.0f} m (troposfer) için geçerli"
        )
    temperature = T0 - LAPSE_RATE * altitude
    pressure = P0 * (temperature / T0) ** _PRESSURE_EXPONENT
    density = pressure / (R_AIR * temperature)
    return AtmosphereState(temperature, pressure, density)


def air_density(altitude: float) -> float:
    """Kısa yol: sadece yoğunluk [kg/m³]."""
    return atmosphere(altitude).density


GAMMA_AIR = 1.4  # havanın özgül ısı oranı


def speed_of_sound(altitude: float) -> float:
    """Ses hızı [m/s]: yalnızca sıcaklığa bağlıdır, a = √(γ·R·T). Deniz seviyesinde ~340 m/s."""
    return (GAMMA_AIR * R_AIR * atmosphere(altitude).temperature) ** 0.5
