# Sözlük

Projede geçen terimler. Unuttuğunda buraya bak.

## Roket ve motor

| Terim | Açılımı / İngilizcesi | Anlamı |
|---|---|---|
| **RASP** | *Rocket Altitude Simulation Program* (Roket İrtifa Simülasyon Programı) | İlk roket simülasyon programlarından biri. Program artık kullanılmıyor ama motor verisi için tanımladığı `.eng` dosya biçimi standart olarak kaldı. Bizim motor dosyamız bu biçimde. |
| **.eng dosyası** | engine | RASP biçimindeki motor verisi: bir başlık satırı (isim, çap, uzunluk, kütleler, üretici) ve altında `zaman itki` çiftleri. |
| **İtki** | thrust | Motorun roketi ittiği kuvvet. Birimi Newton (N). |
| **İtki eğrisi** | thrust curve | İtkinin zamanla nasıl değiştiğini gösteren eğri. Motor sabit itmez: hızla yükselir, bir süre taşır, yakıt bitince düşer. |
| **Toplam itki** | total impulse | İtki eğrisinin altındaki alan; motorun toplam "gücü". Birimi N·s. L1115 için 5015 N·s. |
| **Motor sınıfı** | impulse class | Toplam itkiye göre harf: her harf bir öncekinin iki katı. L sınıfı 2561-5120 N·s aralığı. |
| **Yanma süresi** | burn time | Motorun itki verdiği süre. L1115 için yaklaşık 5 s. |
| **Yakıt kütlesi** | propellant mass | Yanarak tükenen kütle. Roket yandıkça hafifler. |
| **Boş kütle** | dry mass | Yakıt bittikten sonra kalan kütle. |

## Fizik

| Terim | Açılımı / İngilizcesi | Anlamı |
|---|---|---|
| **Newton'un 2. yasası** | F = m·a | İvme = toplam kuvvet / kütle. Simülatörün kalbi. |
| **Sürükleme** | drag, D | Havanın harekete karşı direnci: `D = ½·ρ·v²·Cd·A`. Hızın karesiyle artar, her zaman harekete ters yöndedir. |
| **Sürükleme katsayısı** | drag coefficient, Cd | Şeklin "aerodinamikliği". Düzgün bir roket ~0,45, paraşüt 1,5-2,2. |
| **Cd·A** | drag area | Sürükleme katsayısı × kesit alanı. Sürüklemeyi belirleyen tek sayı; paraşüt açılınca ~80 kat büyür. |
| **Denge hızı** | terminal velocity | Sürüklemenin ağırlığı tam dengelediği, düşen cismin daha fazla hızlanmadığı hız: `v = √(2·m·g / (ρ·Cd·A))`. |
| **İtki/ağırlık oranı** | thrust-to-weight | Ortalama itki ÷ kalkış ağırlığı. Güvenli kalkış için genelde > 5. |
| **Uçuş evresi** | flight phase | Yükseliş, sürüklenme paraşütü, ana paraşüt. Her evrede Cd·A farklı. |
| **İki aşamalı kurtarma** | dual deployment | Tepe noktasında küçük sürüklenme (drogue) paraşütü, alçakta büyük ana paraşüt. |
| **Hissedilen ivme** | specific force | İvmeölçerin okuduğu değer: yerçekimi hariç kuvvetler / kütle. Serbest düşüşte 0, rampada +1 g. |
| **g** | | Yerçekimi ivmesi, 9,81 m/s². "11 g" = 11 × 9,81 m/s². |
| **Tepe noktası** | apogee | Roketin ulaştığı en yüksek nokta; hızın artıdan eksiye geçtiği an. Sürüklenme paraşütü burada açılır. |
| **Rampa çıkış hızı** | rail exit velocity | Roketin fırlatma rayını terk ettiği andaki hız. Kanatçıkların roketi düz tutabilmesi için genelde > 20-30 m/s istenir. |
| **Yanma sonu** | burnout | Motorun itkisinin bittiği an. Sonrasında roket süzülerek (coast) tepe noktasına çıkar. |
| **Mach sayısı** | Mach number | Hız ÷ ses hızı. Mach 1 = ses hızı (~340 m/s). Mach 0,8 üstünde hava sıkışmaya başlar, Cd belirgin artar. |
| **Ses hızı** | speed of sound | `a = √(γ·R·T)`; yalnızca sıcaklığa bağlı. Soğuk havada daha düşük. |
| **Olay tespiti** | event detection | Simülasyonda bir şeyin (tepe noktası, paraşüt irtifası) iki adım arasında gerçekleştiğini fark edip anını interpolasyonla bulmak. |

## Sayısal yöntemler

| Terim | Açılımı / İngilizcesi | Anlamı |
|---|---|---|
| **RK4** | *Runge-Kutta, 4. derece* (Carl Runge ve Martin Kutta, ~1900) | Eğime adım başına 4 kez bakıp (başta, 2 kez ortada, sonda) 1-2-2-1 ağırlıklı ortalamasını alan çözücü. Adım yarıya inince hata 16 kat küçülür. |
| **Euler yöntemi** | Euler method | En basit çözücü: eğime sadece adımın başında bakar. Adım yarıya inince hata ancak yarıya iner; hata zamanla birikir. |
| **Adım boyu** | time step, dt | Simülasyonun bir adımda ilerlediği süre (bizde 0,01 s). Küçüldükçe sonuç doğrulaşır ama hesap uzar. |
| **Yakınsama derecesi** | order of convergence | Adım küçüldükçe hatanın ne kadar hızlı azaldığı. 1. derece: 2 kat, 4. derece: 16 kat. |
| **Diferansiyel denklem** | ODE | Bir şeyin değişim hızını tanımlayan denklem (ör. "hızın değişimi = ivme"). Simülasyon bunu adım adım çözer. |

## Atmosfer

| Terim | Açılımı / İngilizcesi | Anlamı |
|---|---|---|
| **ISA** | *International Standard Atmosphere* (Uluslararası Standart Atmosfer) | Havacılıkta herkesin kullandığı "ortalama gün" atmosferi: deniz seviyesinde 15 °C, 1013,25 hPa. |
| **Troposfer** | troposphere | Atmosferin en alt katmanı (0-11 km). Burada sıcaklık her 1 km'de 6,5 °C düşer. |
| **Hava yoğunluğu** | air density, ρ (ro) | 1 m³ havanın kütlesi. Deniz seviyesinde 1,225 kg/m³; 3 km'de %26 daha az. Sürüklemeyi doğrudan belirler. |
| **Hidrostatik denge** | hydrostatic equilibrium | Bir hava katmanındaki basıncı, üstündeki havanın ağırlığının belirlemesi: `dP/dh = −ρ·g`. ISA formülleri buradan türetilir. |

## Yazılım

| Terim | Anlamı |
|---|---|
| **Terminal** | Komut yazdığın pencere (ör. Windows Terminal, PyCharm'daki terminal paneli). |
| **Kabuk (shell)** | Terminalin içinde komutları anlayıp çalıştıran program. Her birinin kendi dili var: PowerShell, cmd, Git Bash. |
| **Sanal ortam (.venv)** | Projeye özel Python paket klasörü. Projeler birbirinin paketlerini bozmaz. |
| **Tek sorumluluk** | Her modülün tek bir işi olması (atmosfer sadece atmosferi, motor sadece motoru bilir). |
| **dataclass (frozen)** | Değerleri isimleriyle tutan, oluşturulduktan sonra değiştirilemeyen Python veri yapısı. |
| **Doğrusal interpolasyon** | İki ölçüm noktasının arasını düz çizgiyle doldurmak. |
| **Yamuk kuralı** | Eğrinin altındaki alanı küçük yamukların toplamıyla hesaplamak. Parçalı doğrusal bir eğri için tam sonuç verir. |
