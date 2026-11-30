import math
import warnings

import pytest

from rocketsim.presets import teknofest_reference
from rocketsim.rocket import G0, Parachute


@pytest.fixture(scope="module")
def rocket():
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", UserWarning)  # motor dosyasındaki bilinen tekrar uyarısı
        return teknofest_reference()


def test_parachute_area():
    p = Parachute("deneme", diameter=2.0, cd=1.5)
    assert p.area == pytest.approx(math.pi)
    assert p.drag_area == pytest.approx(1.5 * math.pi)


def test_masses(rocket):
    assert rocket.liftoff_mass == pytest.approx(10.0 + 4.404)
    assert rocket.burnout_mass == pytest.approx(10.0 + 4.404 - 2.394)


def test_mass_decreases_during_burn(rocket):
    assert rocket.mass(0) > rocket.mass(2.5) > rocket.mass(5.0)


def test_body_drag_area(rocket):
    assert rocket.reference_area == pytest.approx(math.pi * 0.07**2)
    assert rocket.drag_area == pytest.approx(0.45 * math.pi * 0.07**2)


def test_thrust_to_weight_is_safe(rocket):
    assert 5 < rocket.thrust_to_weight < 10


@pytest.mark.parametrize("chute, air_density, low, high", [
    ("drogue", 1.0, 20, 30),   # ~2 km'de, hızlı ama kontrollü
    ("main", 1.2, 5, 7),       # yere yakın, yumuşak iniş
])
def test_parachutes_give_target_descent_speeds(rocket, chute, air_density, low, high):
    # Denge hızı: sürükleme = ağırlık  ->  v = sqrt(2·m·g / (ρ·CdA))
    drag_area = getattr(rocket, chute).drag_area + rocket.drag_area
    v = math.sqrt(2 * rocket.burnout_mass * G0 / (air_density * drag_area))
    assert low < v < high
