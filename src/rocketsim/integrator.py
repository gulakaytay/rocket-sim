"""Sayısal çözücüler: "şu anki eğimi biliyorsam dt saniye sonra neredeyim?"

Fizik modülü dy/dt = f(t, y) fonksiyonunu verir (y = [irtifa, hız]).
Bu modül fizikten habersizdir; herhangi bir f ile çalışır.

Euler (1. derece): eğime bir kez, adımın başında bakar.
    Adım yarıya inince hata yarıya iner.
RK4 (Runge-Kutta, 4. derece): eğime dört kez bakar (başta, iki kez ortada,
    sonda) ve 1-2-2-1 ağırlıklı ortalamasını alır.
    Adım yarıya inince hata 16 kat küçülür.
"""

from collections.abc import Callable

import numpy as np

Derivative = Callable[[float, np.ndarray], np.ndarray]


def euler_step(f: Derivative, t: float, y: np.ndarray, dt: float) -> np.ndarray:
    return y + dt * f(t, y)


def rk4_step(f: Derivative, t: float, y: np.ndarray, dt: float) -> np.ndarray:
    k1 = f(t, y)                            # başlangıçtaki eğim
    k2 = f(t + dt / 2, y + dt / 2 * k1)     # ortadaki eğim (k1 ile ilerleyerek)
    k3 = f(t + dt / 2, y + dt / 2 * k2)     # ortadaki eğim (daha iyi tahminle)
    k4 = f(t + dt, y + dt * k3)             # sondaki eğim
    return y + dt * (k1 + 2 * k2 + 2 * k3 + k4) / 6
