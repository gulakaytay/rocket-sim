import pytest

from rocketsim.atmosphere import air_density, atmosphere, speed_of_sound

# Resmi ISA tablosu değerleri (irtifa [m], yoğunluk [kg/m³], basınç [Pa], sıcaklık [K])
ISA_TABLE = [
    (0, 1.2250, 101_325, 288.15),
    (1_000, 1.1117, 89_875, 281.65),
    (5_000, 0.7364, 54_020, 255.65),
    (11_000, 0.3639, 22_632, 216.65),
]


@pytest.mark.parametrize("altitude, density, pressure, temperature", ISA_TABLE)
def test_matches_isa_table(altitude, density, pressure, temperature):
    state = atmosphere(altitude)
    assert state.density == pytest.approx(density, rel=1e-3)
    assert state.pressure == pytest.approx(pressure, rel=1e-3)
    assert state.temperature == pytest.approx(temperature, abs=0.01)


def test_density_decreases_with_altitude():
    densities = [air_density(h) for h in range(0, 11_001, 500)]
    assert all(a > b for a, b in zip(densities, densities[1:]))


@pytest.mark.parametrize("altitude", [-1, 11_001])
def test_rejects_altitudes_outside_troposphere(altitude):
    with pytest.raises(ValueError):
        atmosphere(altitude)


@pytest.mark.parametrize("altitude, expected", [(0, 340.3), (11_000, 295.1)])
def test_speed_of_sound(altitude, expected):
    assert speed_of_sound(altitude) == pytest.approx(expected, abs=0.1)
