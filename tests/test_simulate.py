import warnings

import pytest

from rocketsim.integrator import euler_step
from rocketsim.physics import Phase
from rocketsim.presets import teknofest_reference
from rocketsim.simulate import simulate


@pytest.fixture(scope="module")
def rocket():
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", UserWarning)
        return teknofest_reference()


@pytest.fixture(scope="module")
def flight(rocket):
    return simulate(rocket)


def test_events_happen_in_order(flight):
    order = ["liftoff", "rail_exit", "burnout", "apogee", "main_deploy", "landing"]
    times = [flight.events[name].time for name in order]
    assert times == sorted(times)


def test_apogee_is_where_velocity_is_zero(flight):
    assert flight.apogee.velocity == pytest.approx(0.0, abs=1e-6)
    assert flight.apogee.altitude == pytest.approx(flight.altitudes.max(), abs=0.5)


def test_rail_exit_speed_is_safe(flight):
    # Kanatçıkların roketi düz tutabilmesi için genelde > 20-30 m/s istenir
    assert flight.events["rail_exit"].velocity > 25


def test_main_deploys_at_configured_altitude(flight, rocket):
    assert flight.events["main_deploy"].altitude == pytest.approx(rocket.main_deploy_altitude)


def test_lands_gently_under_main(flight):
    assert -7 < flight.events["landing"].velocity < -5


def test_phases_follow_events(flight):
    assert flight.phases[0] is Phase.ASCENT
    assert flight.phases[-1] is Phase.MAIN
    assert Phase.DROGUE in flight.phases


def test_result_does_not_depend_on_step_size(rocket, flight):
    # dt 10 kat küçülünce tepe noktası 1 m'den az değişmeli (sonuç yakınsamış)
    fine = simulate(rocket, dt=0.001)
    assert fine.apogee.altitude == pytest.approx(flight.apogee.altitude, abs=1.0)


def test_euler_also_flies_but_less_accurately(rocket, flight):
    euler = simulate(rocket, step=euler_step)
    assert "landing" in euler.events
    assert euler.apogee.altitude == pytest.approx(flight.apogee.altitude, rel=0.05)


def test_higher_launch_site_flies_higher(rocket, flight):
    sea_level = simulate(rocket, launch_altitude=0.0)
    assert flight.apogee.altitude > sea_level.apogee.altitude
