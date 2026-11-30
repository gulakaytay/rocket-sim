"""Çözücüleri, kesin çözümünü bildiğimiz bir problemle test ediyoruz: yay-kütle sistemi.

    ivme = -konum   ->   konum(t) = cos(t),  hız(t) = -sin(t)

Bu salınım, hataların birikmesini çok net gösterir: yanlış bir çözücüde
salınımın genliği zamanla büyür ya da söner.
"""

import math

import numpy as np
import pytest

from rocketsim.integrator import euler_step, rk4_step


def oscillator(t, y):
    position, velocity = y
    return np.array([velocity, -position])


def solve(step, dt, t_end=10.0):
    y, t = np.array([1.0, 0.0]), 0.0
    for _ in range(round(t_end / dt)):
        y = step(oscillator, t, y, dt)
        t += dt
    return y


def error(step, dt, t_end=10.0):
    return abs(solve(step, dt, t_end)[0] - math.cos(t_end))


def test_rk4_is_very_accurate():
    assert error(rk4_step, dt=0.01) < 1e-9


def test_rk4_beats_euler_by_orders_of_magnitude():
    assert error(rk4_step, 0.01) * 1e6 < error(euler_step, 0.01)


@pytest.mark.parametrize("step, order", [(euler_step, 1), (rk4_step, 4)])
def test_convergence_order(step, order):
    # Adım yarıya inince hata 2^derece kat küçülmeli (Euler: 2, RK4: 16)
    ratio = error(step, 0.02) / error(step, 0.01)
    assert ratio == pytest.approx(2**order, rel=0.1)


def test_euler_gains_energy_rk4_conserves_it():
    # Sürtünmesiz bir yayın enerjisi sabit kalmalı: ½(konum² + hız²) = 0.5
    def energy(y):
        return 0.5 * (y[0] ** 2 + y[1] ** 2)

    assert energy(solve(euler_step, 0.01)) > 0.55              # Euler %10+ enerji "uydurur"
    assert energy(solve(rk4_step, 0.01)) == pytest.approx(0.5, abs=1e-9)


def test_constant_acceleration_is_exact_with_rk4():
    # Serbest düşüş (yalnız yerçekimi): kesin çözüm parabol, RK4 bunu tam bulur
    def falling(t, y):
        return np.array([y[1], -9.81])

    y = np.array([100.0, 0.0])
    for i in range(300):
        y = rk4_step(falling, i * 0.01, y, 0.01)
    assert y[0] == pytest.approx(100 - 0.5 * 9.81 * 3.0**2, abs=1e-9)
    assert y[1] == pytest.approx(-9.81 * 3.0, abs=1e-9)
