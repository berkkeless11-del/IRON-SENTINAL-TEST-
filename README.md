# Iron Sentinal — 2D Masaüstü Oyunu

Bu, "Iron Sentinal" hikâyesinin gerçek, bağımsız bir masaüstü oyunu olarak Python + Pygame ile
yazılmış hâlidir. Tarayıcıya veya Chrome'a ihtiyaç duymaz; bilgisayarınızda çalışan sıradan bir
programdır, tıpkı not defteri veya bir oyun gibi. Bu yüzden Steam, itch.io gibi yerlerde
**yayınlamaya uygun bir temel** oluşturur.

İçerik: 5 bölüm, 25 insan karakter + MJD-04 ve türevleri, göz/kol animasyonlu diyalog sahneleri,
ve 4 farklı oynanış türü (şirket gezme, tank savaşı, tünelde sızma, final boss dövüşü).

## Çalıştırmak (test etmek) için

1. Bilgisayarınızda Python 3.10+ kurulu olmalı (yoksa python.org'dan indirin; "Add to PATH"
   kutusunu işaretlemeyi unutmayın).
2. Bu klasörde bir terminal açın ve şunu çalıştırın:
   ```
   pip install -r requirements.txt
   python main.py
   ```
3. Oyun 1280x720 bir pencerede açılır.

### Kontroller
- **Ok tuşları / WASD**: hareket (8 yönlü, serbest)
- **SPACE**: ateş et (yalnızca MJD-04'ü kontrol ettiğiniz tank bölümünde)
- **E**: etkileşim (tünelde hat kesme, final bölümde kapatma düzeneğine müdahale)
- **ENTER**: sinematiği atla / menüde başlat / bitişte yeniden oyna
- **R**: bir görevde ölürseniz yeniden deneyin
- **ESC**: çıkış

İYİ OYUNLAR :)
