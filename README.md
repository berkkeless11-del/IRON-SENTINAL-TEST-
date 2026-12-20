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

## Gerçek bir Windows .exe üretmek

Bir Windows `.exe` dosyası ancak gerçek bir Windows üzerinde üretilebilir (ben Linux üzerinde
çalışıyorum, siz de Windows'unuz olmadığını söylediniz). Bu yüzden klasörün içine, **GitHub'ın
kendi Windows bilgisayarlarında sizin için otomatik derleme yapan** bir ayar dosyası
(`.github/workflows/build-windows.yml`) koydum. Tek yapmanız gereken dosyaları GitHub'a
yüklemek; gerisini GitHub ücretsiz olarak halleder. Hiç kod yazmanıza, komut satırı
kullanmanıza ya da Windows bilgisayara ihtiyacınız yok:

1. **github.com**'a gidip ücretsiz bir hesap açın (yoksa).
2. Sağ üstten **"New repository"** ile yeni, herkese açık (public) bir depo oluşturun; bir isim
   verin (örn. `iron-sentinal`). "Add a README" kutusunu işaretlemeyin.
3. Oluşan boş depo sayfasında **"uploading an existing file"** bağlantısına tıklayın.
4. Bu zip'in içindeki **tüm dosya ve klasörleri** (`main.py`, `content.py`, `draw.py`,
   `requirements.txt`, `README.md` ve `.github` klasörünü) oraya sürükleyip bırakın ve
   **"Commit changes"** deyin. (`.github` klasörü gizli göründüğü için bilgisayarınızın dosya
   gezgininde görünmeyebilir — görünmüyorsa gezgininizde "gizli dosyaları göster" ayarını açın.)
5. Depo sayfasının üstündeki **"Actions"** sekmesine girin. "Build Windows EXE" adlı bir çalışma
   otomatik başlayacak (sarı nokta = çalışıyor, yeşil tik = bitti; yaklaşık 2-3 dakika sürer).
6. Çalışma bitince üzerine tıklayın, en altta **"Artifacts"** bölümünde **"IronSentinal-Windows"**
   yazan zip'i indirin. İçinden çıkan **`IronSentinal.exe`** çift tıklamayla çalışan, bağımsız bir
   Windows oyunudur — artık bunu paylaşabilir ya da itch.io'ya yükleyebilirsiniz.

Oyunu güncellediğinizde (örneğin `content.py`'da bir diyalog değiştirdiğinizde), değişen dosyayı
aynı şekilde yeniden yükleyip "Commit changes" demeniz yeterli; GitHub otomatik olarak yeni bir
`.exe` derler.

### Kendi bilgisayarınızda (Windows'unuz varsa) manuel yol

```
pip install pyinstaller
pyinstaller --onefile --windowed --name "IronSentinal" main.py
```
Birkaç dakika sonra `dist/IronSentinal.exe` oluşur. `--windowed` bayrağı arka planda siyah bir
konsol penceresi açılmasını önler.

## Yayınlamak

- **itch.io** (en kolay yol): "New project" oluşturun, yukarıdaki adımla ürettiğiniz
  `IronSentinal.exe` dosyasını (içinde ne varsa, PyInstaller'ın oluşturduğu `dist` klasörünü zip'leyerek)
  yükleyin, "Windows" platformunu işaretleyin. Ayrıca kaynak kodu zip olarak da yükleyebilirsiniz.
- **Steam**: Steamworks hesabı ve ek entegrasyon (başarımlar, bulut kayıt vb.) gerektirir; bu
  README bunu kapsamıyor, ama oyunun kendisi (yukarıdaki .exe) Steam'in beklediği türden sıradan
  bir Windows uygulamasıdır, yani temel olarak uyumludur.

## Dosyalar

- `main.py` — oyun döngüsü, durum makinesi, oynanış mantığı
- `content.py` — SADECE VERİ: 25 karakterin kadrosu ve 5 bölümün tüm diyalog/sahne/görev akışı.
  Metni değiştirmek, yeni bir karakter eklemek ya da bir sahneyi uzatmak istiyorsanız genelde
  yalnızca bu dosyayı düzenlemeniz yeterli olur.
- `draw.py` — çizim yardımcıları (portreler, göz kırpma/bakış animasyonu, kuşbakışı karakterler,
  arka planlar)
- `requirements.txt` — pip bağımlılığı (yalnızca `pygame`)

## Şu an dahil olmayanlar (kolayca eklenebilir)

- **Ses/müzik**: Hiç ses dosyası yok. Eklemek için `pygame.mixer.music.load("assets/muzik.ogg")`
  ve `pygame.mixer.Sound("assets/efekt.wav")` satırlarını `main.py`'a eklemeniz yeterli; kod bu
  konuda size yardımcı olmaya hazır bir yapıda (`update`/`draw` fonksiyonları net ayrılmış durumda).
- **Gerçek illüstrasyon/sprite'lar**: Karakterler ve robotlar şu an vektörel (basit şekillerle)
  çizilir, hazır resim/sprite kullanmaz. Kendi çizimlerinizi eklemek isterseniz `draw.py`
  içindeki `draw_portrait`, `draw_topdown` gibi fonksiyonları `pygame.image.load(...)` ile
  değiştirebilirsiniz.
- **Tam ekran / çözünürlük seçimi**: Şu an sabit 1280x720 pencere. `main.py`'ın en üstündeki
  `W, H = 1280, 720` satırından değiştirebilirsiniz.

## Bilinen sınırlar

Bu ilk oynanabilir sürüm; hikâye ve 5 bölümün tamamı uçtan uca test edilmiş ve bitirilebilir
durumda. Yine de bu, "GTA 5 kalitesinde 3B grafikler" değil, **stil olarak sade, vektörel 2B**
bir oyundur — Pygame bu ölçekte bunu sağlar. Dilerseniz bir sonraki adımda ses, daha ayrıntılı
sahne dekoru veya ek bölümler ekleyebiliriz.
