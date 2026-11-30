# rocket-sim

Gerçek motor verisi, standart atmosfer modeli ve RK4 çözücüsüyle Teknofest ölçeğindeki bir roketin
kalkıştan paraşütle inişine kadar bütün uçuşunu simüle eden 1 boyutlu bir uçuş simülatörü.

![Yükseliş profili](figures/ascent.png)

## Sonuç: referans roket

140 mm gövde, 14,4 kg kalkış kütlesi, Cesaroni L1115 motor (5015 N·s), iki aşamalı kurtarma, 1000 m rakımdan fırlatma.

| Olay | Zaman | İrtifa | Hız |
|---|---:|---:|---:|
| Raydan ayrılma (5 m) | 0,33 s | 5 m | 31,3 m/s |
| Yanma sonu | 5,00 s | 938 m | 268,5 m/s |
| **Tepe noktası** → sürüklenme paraşütü | 23,59 s | **2958 m** | 0 |
| Ana paraşüt | 126,97 s | 500 m | −22,8 m/s |
| İniş | 206,74 s | 0 | −6,1 m/s |

En yüksek hız 289 m/s (Mach 0,87), en yüksek ivme 12 g.

![Tüm uçuş](figures/full_flight.png)

## Mimari

```
src/rocketsim/
├── atmosphere.py   ISA troposfer modeli: irtifaya göre sıcaklık, basınç, yoğunluk, ses hızı
├── motor.py        RASP (.eng) okuyucu: itki eğrisi, toplam itki, yanan yakıt kütlesi
├── rocket.py       Gövde, sürükleme, iki aşamalı paraşüt sistemi
├── presets.py      Hazır roket tanımları (Teknofest referans roketi)
├── physics.py      Hareket denklemi: itki, sürükleme, yerçekimi, yer teması -> ivme
├── integrator.py   Euler ve RK4 çözücüleri (fizikten bağımsız)
├── simulate.py     Ana döngü ve olay tespiti: ray, yanma sonu, tepe noktası, paraşütler, iniş
└── plots.py        Grafikler (hesap yapmaz, yalnızca sonucu çizer)
```

Her modülün tek bir işi var: atmosfer fizikten, çözücü roketten habersiz. Her parça ayrı test ediliyor.

## Doğrulama

- **Atmosfer:** Resmi ISA tablosuyla %0,1 içinde.
- **Motor:** Toplam itki, sertifika değeriyle (5015 N·s) %0,1 içinde.
- **Çözücü:** Kesin çözümü bilinen yay-kütle sistemiyle. RK4'ün 4. derece, Euler'in 1. derece yakınsadığı ölçülüyor.
- **Simülasyon:** Adım boyu 10 kat küçültüldüğünde tepe noktası 1 m'den az değişiyor; ana paraşütle iniş hızı, elle hesaplanan denge hızıyla eşleşiyor.

Toplam 49 test: `python -m pytest`

## Varsayımlar ve sınırlar

- **1 boyutlu:** Dikey uçuş; rüzgar ve rampa açısı yok.
- **Sabit Cd:** Gerçekte Mach 0,8 üstünde sürükleme artar. Bu uçuşta Mach 0,87'ye çıkıldığı için gerçek tepe noktası muhtemelen biraz daha düşüktür.
- **Sabit yerçekimi:** 3 km'de gerçek değerden %0,1 fark.
- **Anlık paraşüt açılması:** Gerçekte paraşütün dolması birkaç saniye sürer.

## Çalıştırma

```bash
py -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt

python run.py                                  # 1000 m rakım, grafiklerle
python run.py --launch-altitude 0 --dt 0.001   # deniz seviyesi, daha küçük adım
python -m pytest                               # testler
```

Terimler için: [docs/SOZLUK.md](docs/SOZLUK.md)

## Veri

Motor itki eğrisi: [thrustcurve.org](https://www.thrustcurve.org/simfiles/5f4294d20002e9000000014b/), Cesaroni 5015L1115-P, üretici verisi.
