"""Roket motoru: itki eğrisi ve yakıt kütlesi.

Motor verisi RASP (.eng) formatından okunur. Bu, model ve amatör roketçilikte
standart hâline gelmiş düz metin formatıdır:

    ; yorum satırları noktalı virgülle başlar
    L1115  75.0 621.00 0 2.39400 4.40400 CTI
    ^isim  ^çap ^uzunluk ^gecikme ^yakıt ^toplam ^üretici
           [mm] [mm]             [kg]   [kg]
       0.01      45.46       <- zaman [s], itki [N]
       ...
       5.00       0.00

Ölçüm noktalarının arası doğrusal olarak doldurulur. Yakıt, verilen itkiyle
orantılı olarak yanar: toplam itkinin %40'ı verildiyse yakıtın %40'ı bitmiştir.
"""

import warnings
from dataclasses import dataclass
from pathlib import Path

import numpy as np


@dataclass(frozen=True)
class Motor:
    name: str
    manufacturer: str
    diameter: float         # [m]
    length: float           # [m]
    propellant_mass: float  # başlangıçtaki yakıt [kg]
    total_mass: float       # yakıt + gövde [kg]
    times: np.ndarray       # [s], 0'dan başlar, artan sırada
    thrusts: np.ndarray     # [N]

    def __post_init__(self):
        # Her ölçüm noktasına kadar biriken itki (yamuk kuralı). Eğri parçalı doğrusal
        # olduğu için bu hesap yaklaşık değil, tam sonuçtur.
        segments = np.diff(self.times) * (self.thrusts[:-1] + self.thrusts[1:]) / 2
        object.__setattr__(self, "_cumulative", np.concatenate([[0.0], np.cumsum(segments)]))

    @property
    def burn_time(self) -> float:
        return float(self.times[-1])

    @property
    def total_impulse(self) -> float:
        return float(self._cumulative[-1])

    @property
    def dry_mass(self) -> float:
        """Yakıt bittikten sonra kalan motor gövdesi [kg]."""
        return self.total_mass - self.propellant_mass

    def thrust(self, t: float) -> float:
        """t anındaki itki [N]. Ateşlemeden önce ve yanma bittikten sonra 0."""
        if t <= 0.0 or t >= self.burn_time:
            return 0.0
        return float(np.interp(t, self.times, self.thrusts))

    def impulse_until(self, t: float) -> float:
        """0'dan t anına kadar verilen toplam itki [N·s]."""
        if t <= 0.0:
            return 0.0
        if t >= self.burn_time:
            return self.total_impulse
        i = int(np.searchsorted(self.times, t, side="right")) - 1
        # Son ölçüm noktasından t'ye kadarki küçük yamuğu ekle
        return float(self._cumulative[i] + (t - self.times[i]) * (self.thrusts[i] + self.thrust(t)) / 2)

    def mass(self, t: float) -> float:
        """t anındaki motor kütlesi [kg]: gövde + kalan yakıt."""
        burned_fraction = self.impulse_until(t) / self.total_impulse
        return self.dry_mass + self.propellant_mass * (1.0 - burned_fraction)


def load_eng(path: str | Path) -> Motor:
    """RASP (.eng) dosyasından motor oluşturur."""
    lines = [
        line.strip()
        for line in Path(path).read_text(encoding="utf-8").splitlines()
        if line.strip() and not line.strip().startswith(";")
    ]
    if len(lines) < 2:
        raise ValueError(f"{path}: başlık satırı ve en az bir ölçüm noktası gerekli")

    header = lines[0].split()
    if len(header) != 7:
        raise ValueError(f"{path}: başlıkta 7 alan bekleniyordu, {len(header)} bulundu: {lines[0]!r}")
    name, diameter_mm, length_mm, _delays, prop_kg, total_kg, manufacturer = header

    points = np.array([line.split()[:2] for line in lines[1:]], dtype=float)
    times, thrusts = _clean_points(points[:, 0], points[:, 1], path)

    return Motor(
        name=name,
        manufacturer=manufacturer,
        diameter=float(diameter_mm) / 1000,
        length=float(length_mm) / 1000,
        propellant_mass=float(prop_kg),
        total_mass=float(total_kg),
        times=times,
        thrusts=thrusts,
    )


def _clean_points(times: np.ndarray, thrusts: np.ndarray, path) -> tuple[np.ndarray, np.ndarray]:
    """Ölçüm noktalarını doğrular ve düzeltir."""
    if np.any(thrusts < 0):
        raise ValueError(f"{path}: negatif itki değeri var")
    if np.any(np.diff(times) < 0):
        raise ValueError(f"{path}: zamanlar artan sırada değil")

    # Aynı zamana sahip noktalardan sonuncusunu tut
    is_last_of_its_time = np.append(np.diff(times) > 0, True)
    dropped = int((~is_last_of_its_time).sum())
    if dropped:
        warnings.warn(f"{path}: aynı zamana sahip {dropped} ölçüm noktası atıldı (her zamanın sonuncusu tutuldu)")
        times, thrusts = times[is_last_of_its_time], thrusts[is_last_of_its_time]

    # RASP'ta t=0 anındaki itki 0 kabul edilir; dosyada yazmıyorsa ekle
    if times[0] > 0:
        times, thrusts = np.insert(times, 0, 0.0), np.insert(thrusts, 0, 0.0)

    return times, thrusts
