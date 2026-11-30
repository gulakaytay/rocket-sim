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
