import math
import warnings

import numpy as np
import pytest

from rocketsim.atmosphere import air_density
from rocketsim.physics import Phase, derivatives, drag_area, forces
from rocketsim.presets import teknofest_reference
from rocketsim.rocket import G0


@pytest.fixture(scope="module")
def rocket():
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", UserWarning)
        return teknofest_reference()


def test_sits_on_pad_before_ignition(rocket):
    f = forces(t=0.0, altitude=0.0, velocity=0.0, rocket=rocket, phase=Phase.ASCENT)
    assert f.on_ground
    assert f.acceleration == 0.0
    assert f.sensed_acceleration == pytest.approx(G0)  # rampada ivmeölçer +1 g okur


def test_liftoff_acceleration_from_newtons_second_law(rocket):
    t = 1.0
    f = forces(t, altitude=0.0, velocity=0.0, rocket=rocket, phase=Phase.ASCENT)
    m = rocket.mass(t)
    assert f.drag == 0.0  # hız 0 -> sürükleme yok
    assert f.acceleration == pytest.approx((1361.70 - m * G0) / m)


@pytest.mark.parametrize("velocity", [100.0, -100.0])
def test_drag_opposes_motion(rocket, velocity):
    f = forces(t=10.0, altitude=1000.0, velocity=velocity, rocket=rocket, phase=Phase.ASCENT)
    expected = 0.5 * air_density(1000.0) * 100.0**2 * rocket.drag_area
    assert abs(f.drag) == pytest.approx(expected)
    assert np.sign(f.drag) == -np.sign(velocity)


def test_thinner_air_means_less_drag(rocket):
    low = forces(10.0, 100.0, 150.0, rocket, Phase.ASCENT)
    high = forces(10.0, 2500.0, 150.0, rocket, Phase.ASCENT)
    assert abs(high.drag) < abs(low.drag)


def test_launch_site_elevation_reduces_drag(rocket):
    sea = forces(10.0, 500.0, 150.0, rocket, Phase.ASCENT, launch_altitude=0.0)
    plateau = forces(10.0, 500.0, 150.0, rocket, Phase.ASCENT, launch_altitude=1000.0)
    assert abs(plateau.drag) < abs(sea.drag)


def test_drag_area_grows_with_each_parachute(rocket):
    assert drag_area(rocket, Phase.ASCENT) < drag_area(rocket, Phase.DROGUE) < drag_area(rocket, Phase.MAIN)


def test_terminal_velocity_under_main_has_zero_net_force(rocket):
    # Denge hızında sürükleme ağırlığı tam dengeler -> ivme 0
    m, rho = rocket.burnout_mass, air_density(100.0)
    v_terminal = math.sqrt(2 * m * G0 / (rho * drag_area(rocket, Phase.MAIN)))
    f = forces(t=60.0, altitude=100.0, velocity=-v_terminal, rocket=rocket, phase=Phase.MAIN)
    assert f.acceleration == pytest.approx(0.0, abs=1e-9)


def test_free_fall_sensor_reads_almost_zero(rocket):
    # Tepe noktasında hız ~0: sürükleme yok, itki yok -> ivmeölçer 0 okur, gerçek ivme -g
    f = forces(t=20.0, altitude=2500.0, velocity=0.0, rocket=rocket, phase=Phase.ASCENT)
    assert f.sensed_acceleration == pytest.approx(0.0)
    assert f.acceleration == pytest.approx(-G0)


def test_derivatives_returns_velocity_and_acceleration(rocket):
    dy = derivatives(1.0, np.array([0.0, 0.0]), rocket, Phase.ASCENT)
    assert dy[0] == 0.0
    assert dy[1] == pytest.approx(forces(1.0, 0.0, 0.0, rocket, Phase.ASCENT).acceleration)
