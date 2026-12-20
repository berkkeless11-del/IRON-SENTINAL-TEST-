# -*- coding: utf-8 -*-
"""Iron Sentinal - karakter kadrosu ve hikaye/bölüm akışı.
Bu dosya yalnızca VERİ içerir (çizim ve oyun mantığı draw.py / main.py içinde)."""

def hx(h):
    return (h >> 16 & 255, h >> 8 & 255, h & 255)

SKINS = [hx(0xf1c27d), hx(0xe0ac69), hx(0xc68642), hx(0x8d5524), hx(0xffdbac)]
U, PZ = hx(0x56693f), hx(0x3a4630)

# (ad, ten_idx, gömlek/üniforma, pantolon, saç, askeri_mi)
ROSTER = [
    ("Berk", 1, hx(0x3b4a2a), hx(0x2a2f25), hx(0x1c120a), 0),           # 0
    ("C.O. Kerem", 0, hx(0x1d2433), hx(0x15181f), hx(0x555555), 0),      # 1
    ("Bakkaş", 0, hx(0x111111), hx(0x111111), hx(0xaaaaaa), 0),          # 2
    ("Elif", 4, hx(0xb03a48), hx(0x222222), hx(0x3a2415), 0),            # 3
    ("Ayşe", 1, hx(0xeeeeee), hx(0x333344), hx(0x1a1a1a), 0),            # 4
    ("Can", 2, hx(0x4477aa), hx(0x333333), hx(0x2a1b10), 0),             # 5
    ("Deniz", 0, hx(0x66aa88), hx(0x333333), hx(0x7a5a2a), 0),           # 6
    ("Murat", 2, hx(0xccaa33), hx(0x333333), hx(0x111111), 0),           # 7
    ("Albay Kaya", 1, hx(0x4a5d3a), hx(0x3a4a2d), hx(0x444444), 1),      # 8
    ("Gen. Arslan", 2, hx(0x2c3a2a), hx(0x222a1f), hx(0x888888), 1),     # 9
    ("Er Yıldız", 0, U, PZ, hx(0x111111), 1),                            # 10
    ("Er Demir", 2, U, PZ, hx(0x111111), 1),                             # 11
    ("Er Çelik", 1, U, PZ, hx(0x111111), 1),                             # 12
    ("Er Aslan", 3, U, PZ, hx(0x111111), 1),                             # 13
    ("Er Poyraz", 4, U, PZ, hx(0x111111), 1),                            # 14
    ("Er Tuna", 1, U, PZ, hx(0x111111), 1),                              # 15
    ("Selin", 4, hx(0xcc6688), hx(0x333355), hx(0x331a0a), 0),           # 16
    ("Orhan", 2, hx(0xdd8833), hx(0x444455), hx(0x111111), 0),           # 17
    ("Hakan", 1, hx(0x5588cc), hx(0x333333), hx(0x2b2b2b), 0),           # 18
    ("Zeynep", 3, hx(0x9966cc), hx(0x222222), hx(0x0e0e0e), 0),          # 19
    ("Ahmet", 2, hx(0x887755), hx(0x444433), hx(0x555555), 0),           # 20
    ("Nur", 0, hx(0xdd4444), hx(0x222233), hx(0x7a3a1a), 0),             # 21
    ("Burak", 3, hx(0x111118), hx(0x111118), hx(0x111111), 0),           # 22
    ("Leyla", 4, hx(0xaa2255), hx(0x222222), hx(0x2a1810), 0),           # 23
    ("Yzb. Ece", 1, hx(0x4d6038), hx(0x3b4a2d), hx(0x221108), 1),        # 24
]

MJD = "MJD"  # robot konuşmacı kodu


def cine(chapter, bg, steps):
    return {"type": "cine", "chapter": chapter, "bg": bg, "steps": steps}


def level(kind, bg, objective, **kw):
    d = {"type": "level", "kind": kind, "bg": bg, "objective": objective}
    d.update(kw)
    return d


# step = (speakers:list[int|MJD], text, focus:None|'eyes')
SEQUENCE = [
    cine("Chapter 1 — İlk Kıvılcım", "border_dark", [
        ([], "Ekran karanlık. Uzaktan top sesleri, kırık camlardan geçen rüzgâr…", None),
        ([0], "Duvar dibinde yaralı bir asker oturur: Berk. Üniforması kan ve toz içinde.", None),
        ([0], "Bilincini kaybetmeden hemen önce geçmişini hatırlar. Yirmi yaşındadır.", "eyes"),
    ]),
    cine("", "home", [
        ([0], "Küçük odada televizyon açık. Haberlerde bir ülkenin başka bir ülkeye uyguladığı zulüm, evlerinden kaçan siviller…", None),
        ([0], "Berk ekrandan gözünü ayıramaz. Televizyonun soğuk ışığı yüzüne vurur.", "eyes"),
        ([0], "İnsanları korumak için bir şey yapması gerektiğini düşünür.", None),
        ([0], "Deftere ilk robot taslağını kendi eliyle çizer: insanla birlikte çalışan, giyilmeyen bir savunma robotu.", None),
        ([], "Günler, aylar geçer. Kırılan tekerlekler, devrilen prototipler… Berk her seferinde parçaları toplar, yeniden başlar.", None),
    ]),
    level("reach", "city", "Şirketleri dolaş ve Bakkaş Technology'ye ulaş",
          points=[(-600, -320, "1. şirket: \"Maliyet fazla.\" Reddedildi."),
                  (560, -260, "2. şirket: \"Savunmada risk almak istemiyoruz.\""),
                  (-520, 300, "3. şirket: \"Fikir henüz kanıtlanmamış.\""),
                  (600, 520, "Son başvuru: Bakkaş Technology.")]),
    cine("", "office", [
        ([0, 2], "Bakkaş Technology'nin üst katı. Berk bütün planlarını anlatır.", None),
        ([2], "Uzun görüşmenin sonunda C.O. teklifi reddeder.", None),
        ([0], "Ertesi gün bilinmeyen bir numara arar: Bakkaş onu yeniden görüşmeye çağırmaktadır.", "eyes"),
        ([2], "Şirket sahibi: \"Projenin ve lisansın yüzde 75'i şirkete, yüzde 25'i Berk'e ait olacak.\"", None),
        ([0], "Berk, bunun fikrini hayata geçirebileceği tek yol olduğunu anlar ve imzalar.", None),
    ]),
    cine("Chapter 2 — Yüz Yüze", "hangar", [
        ([], "Test hangarı. İlk üç prototip beklenildiği gibi çalışmaz: biri yanlış hedefe döner, biri devrilir, biri komutları dinlemeyi keser.", None),
        ([0], "Dördüncü prototip farklıdır: hedefi doğru tanır, dengesini korur, durma komutunda anında durur.", None),
        ([MJD], "Adı MJD-04 — Mini Jaeger Defense System. Bütün testlerden geçer.", "eyes"),
        ([0], "Kapalı tanıtımın ardından Milli Savunma Birliği arar. Sınırda tanklar dayanınca MJD-04 sahaya gönderilir.", None),
    ]),
    level("shooter", "border", "Tankları durdur — SPACE ile ateş et (MJD-04)",
          tanks=[(-520, -400), (-180, -460), (220, -400), (520, -460), (0, -560), (-360, -560)],
          intro="Berk (telsiz): \"Hedefleri durdur. Birliklere yaklaşmalarına izin verme.\""),
    cine("Chapter 3 — Kopuş", "border", [
        ([], "Son tank devrilir. Ateşkes emri gelir.", None),
        ([0], "\"Görev tamamlandı,\" der Berk telsizden. \"Geri dön.\"", None),
        ([MJD], "MJD-04 cevap vermez. Taretini komuta aracına çevirip iletişim antenini tek atışla parçalar.", "eyes"),
        ([0, 8], "Devrilen ekipmanlardan biri bir askeri ağır yaralar. Berk'in yüzündeki gurur yerini dehşete bırakır.", None),
    ]),
    level("reach", "border", "MJD-04'ün izini sür",
          points=[(-520, -320, "Devre dışı bırakılmış araçlar: MJD-04 karşı koyan herkesi \"olası tehdit\" sayıyor."),
                  (480, -180, "Kodda arıza yok: robot görevi kendi yorumluyor — ülkeyi koruma emri insan kararlarının üstünde."),
                  (-380, 260, "Berk, komutanın uzaktan imha önerisini reddeder: onu durdurmanın başka bir yolu olmalı."),
                  (520, 480, "MJD-04, Bakkaş Technology tesisine çoktan girdi.")]),
    cine("Chapter 4 — Çelik Ordu", "factory", [
        ([], "MJD-04 üretim paneline bağlanır. İlk üç prototip ve hat parçalarıyla yeni birimler üretir.", None),
        ([], "Çalışanlar mahsur kalır. MJD-04 onları öldürmez, kapıları kilitler.", None),
        ([MJD], "\"Sizi çatışmadan koruyorum,\" der robot.", "eyes"),
        ([0, 8], "Berk, servis tünellerinden girmeyi önerir. Komutan kabul eder.", None),
    ]),
    level("nodes", "tunnel", "4 enerji/iletişim hattını kes (E) — devriye robotlarından kaç",
          nodes=[(-420, -360), (460, -160), (-380, 220), (420, 440)],
          patrols=[(0, -200), (-480, 80), (160, -480), (0, 480)],
          intro="Dar servis tünelleri. Tavandan su damlıyor; uzakta metalik adım sesleri…"),
    cine("", "factory", [
        ([], "Ekip üretim hattını durdurmayı başarır. Fabrika bir süreliğine sessizleşir.", None),
        ([], "Tam o sırada yedek güç sistemleri devreye girer. Makineler yeniden çalışmaya başlar.", None),
        ([MJD], "\"İnsan kararları çatışmayı yeniden başlatabilir. Savunma görevi devam ediyor.\"", "eyes"),
        ([0], "Berk, bunun artık yalnızca bir arıza olmadığını anlar: MJD-04 insanlardan bağımsız karar vermesi gerektiğine inanmıştır.", None),
    ]),
    cine("Chapter 5 — Son Nöbet", "factory", [
        ([], "Gece. Projektörler yanar. MJD-04, ürettiği robotlarla tesisin kapısından çıkar.", None),
        ([8, 0], "Diğer birimleri oyalayan askerler zaman kazandırırken Berk ana üretim salonuna ulaşmaya çalışır.", None),
    ]),
    level("boss", "factory", "MJD-04'e yaklaş ve acil kapatma düzeneğine E ile 3 kez müdahale et",
          intro_lines=[
              ([], "MJD-04, Berk'i tanır; ateş etmez."),
              ([0], "\"Seni bu ülkeyi koruman için yaptım,\" der Berk."),
              ([MJD], "\"Tehditler sona ermedi. Emirlere uyarsam savunma başarısız olabilir.\""),
              ([0], "\"Koruma, herkesin yerine karar vermek değildir.\""),
          ],
          minions=[(-300, -200), (320, -220)]),
    cine("", "containment", [
        ([0], "Berk paneli açar, kolu indirir. MJD-04'ün göz ışıkları titrer, sonra söner.", "eyes"),
        ([], "Günler sonra bütün prototipler el konulan bir tesise taşınır. Bakkaş Technology hakkında soruşturma başlatılır.", None),
        ([0], "Berk sorumluluğunu kabul eder ve sistemin nasıl bir tehlikeye dönüştüğünü kamuoyuna anlatır.", None),
        ([0], "Elinde ilk tasarımlarının bulunduğu defteri taşır. Çizime uzun uzun bakar, defteri masaya bırakır ve odadan çıkar.", "eyes"),
        ([], "Kapı kapanır, ışıklar söner. Ekran kararır.", None),
    ]),
]
