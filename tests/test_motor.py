from pathlib import Path

import numpy as np
import pytest

from rocketsim.motor import load_eng

L1115 = Path(__file__).resolve().parent.parent / "data" / "motors" / "Cesaroni_L1115.eng"


@pytest.fixture(scope="module")
def motor():
    with pytest.warns(UserWarning, match="2 ölçüm noktası atıldı"):
        return load_eng(L1115)


def test_header_is_parsed_with_si_units(motor):
    assert motor.name == "L1115"
    assert motor.manufacturer == "CTI"
    assert motor.diameter == pytest.approx(0.075)
    assert motor.length == pytest.approx(0.621)
    assert motor.propellant_mass == pytest.approx(2.394)
    assert motor.dry_mass == pytest.approx(4.404 - 2.394)


def test_total_impulse_matches_certification(motor):
    # Resmi sertifika değeri: 5015 Ns
    assert motor.total_impulse == pytest.approx(5015, rel=0.005)
    assert motor.burn_time == pytest.approx(5.0)


def test_thrust_values(motor):
    assert motor.thrust(0.0) == 0.0
    assert motor.thrust(0.08) == pytest.approx(1713.25)       # zirve
    assert motor.thrust(1.14) == pytest.approx((1361.70 + 1339.45) / 2)  # iki noktanın tam ortası
    assert motor.thrust(-1.0) == 0.0
    assert motor.thrust(6.0) == 0.0


def test_impulse_until_agrees_with_numerical_integration(motor):
    t = np.linspace(0, 2.0, 200_001)
    numeric = np.trapezoid([motor.thrust(x) for x in t], t)
    assert motor.impulse_until(2.0) == pytest.approx(numeric, rel=1e-6)


def test_mass_goes_from_full_to_dry(motor):
    assert motor.mass(0.0) == pytest.approx(4.404)
    assert motor.mass(10.0) == pytest.approx(motor.dry_mass)
    masses = [motor.mass(t) for t in np.linspace(0, 5, 101)]
    assert all(a >= b for a, b in zip(masses, masses[1:]))


def _write(tmp_path, body):
    path = tmp_path / "test.eng"
    path.write_text("; deneme\nT100 29 100 0 0.1 0.2 TST\n" + body, encoding="utf-8")
    return path


def test_rejects_times_going_backwards(tmp_path):
    with pytest.raises(ValueError, match="artan sırada"):
        load_eng(_write(tmp_path, "0.5 100\n0.3 50\n1.0 0\n"))


def test_rejects_negative_thrust(tmp_path):
    with pytest.raises(ValueError, match="negatif"):
        load_eng(_write(tmp_path, "0.5 -10\n1.0 0\n"))


def test_adds_zero_thrust_at_ignition(tmp_path):
    m = load_eng(_write(tmp_path, "0.5 100\n1.0 0\n"))
    assert m.times[0] == 0.0 and m.thrusts[0] == 0.0
    assert m.total_impulse == pytest.approx(0.5 * 100 / 2 + 0.5 * 100 / 2)
