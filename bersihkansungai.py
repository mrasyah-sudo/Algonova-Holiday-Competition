##modul
import pygame
import random
import math
import os
folder_game = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else "."   # folder game ini
pygame.mixer.pre_init(44100, -16, 2, 512)   # siapkan suara sebelum game mulai
pygame.init()

##variabel
lebar_scene = 712                # layar lebar 16:9 supaya pas di layar penuh
tinggi_scene = 400
judul_scene = 'RIVER HERO'
warna_sungai = (40, 120, 200)
warna_tepi = (60, 160, 70)
lebar_sungai = 320
lebar_tepi = (lebar_scene - lebar_sungai) // 2   # tanah di kiri dan kanan sungai
gambar_belakang = "latar_sungai.jpeg"   # opsional, kalau tidak ada pakai warna
gambar_perahu = "perahu.png"
gambar_perahu_ambil = "perahu_ambil.png"   # laki-laki membungkuk saat mengambil sampah (opsional)
gambar_sampah = "botol.png"               # botol
gambar_plastik = "plastik.png"
gambar_ban = "ban.png"
gambar_kabel = "kabel.png"
gambar_ikan = "ikan.png"
gambar_kayu = "kayu.png"
lagu_belakang = "music.mp3"
# efek suara (semua opsional, kalau tidak ada game tetap jalan tanpa suara)
suara_ambil = "suara_ambil.wav"
suara_legendary = "suara_legendary.wav"
suara_kena = "suara_kena.wav"
suara_powerup = "suara_powerup.wav"
suara_bos = "suara_bos.wav"
nama_suara = {"ambil": suara_ambil, "legendary": suara_legendary, "kena": suara_kena,
              "powerup": suara_powerup, "bos": suara_bos}
nama_cadangan = {"botol.png": ["sampah.png"]}   # kalau botol.png tidak ada, coba nama ini
GAME_RUN = True
GAME_MULAI = False       # False = masih di layar judul
GAME_FINISH = False
bantuan = False          # True = layar judul menampilkan halaman "Cara Bermain" (tekan H)

##cerita pembuka (tampil sebelum layar judul, bisa dilewati dengan tombol S)
cerita_aktif = True      # True = sedang menampilkan cerita
cerita_nomor = 0         # halaman cerita yang sedang tampil (0 sampai 3)
cerita_mulai = 0         # waktu halaman ini mulai tampil
ketik_penuh = False      # True = tulisan langsung tampil semua (setelah tekan SPASI)
kecepatan_ketik = 35     # makin kecil makin cepat huruf muncul (milidetik per huruf)
cerita_teks = [
    "Dulu, sungai ini jernih. Ikan berenang bebas dan anak-anak bermain di tepinya.",
    "Tapi orang mulai membuang sampah ke sungai. Ada botol, plastik, ban, bahkan kabel.",
    "Air jadi keruh. Ikan sulit bernapas, dan sungai pun tercemar.",
    "Sampai suatu hari, seorang pahlawan datang dengan perahunya. Ayo bersihkan sungai!",
]

##tingkat kesulitan (tekan 1 / 2 / 3 di layar judul)
tingkat_pilihan = 2
tingkat = {
    1: {"nama": "Mudah",  "target": 200, "ikan": 1, "jeda_kayu": 1000, "nyawa": 7},
    2: {"nama": "Sedang", "target": 300, "ikan": 2, "jeda_kayu": 700,  "nyawa": 7},
    3: {"nama": "Sulit",  "target": 400, "ikan": 3, "jeda_kayu": 450,  "nyawa": 6},
}
# empat angka ini diisi otomatis dari tingkat yang dipilih
target_skor = 300        # menang kalau poin sampai waktu habis >= angka ini
nyawa_awal = 7           # jumlah hati di awal
jumlah_ikan = 2          # banyak ikan yang hanyut
jeda_kayu = 700          # kayu muncul lagi setelah jarak segini (makin besar makin jarang)

##variabel permainan
skor = 0
nyawa = nyawa_awal       # hati: habis = sungai tercemar, kalah
kebal_lama = 1500         # setelah kehilangan hati, perahu kebal ikan sebentar (milidetik)
kebal_sampai = 0         # kebal sampai waktu ini
keruh = 0                # kekeruhan air 0-100 (hanya tampilan: makin besar air makin kotor)
jumlah_sampah = 5        # banyak sampah yang hanyut bersamaan (jenisnya diundi acak)
kecepatan_arus = 2       # kecepatan sampah dan ikan hanyut
hasil = ""

##tier sampah (makin langka, makin besar poinnya)
# poin         = nilai kalau diambil
# keruh_lolos  = air makin keruh segini kalau sampah lolos
# bersih_ambil = air makin jernih segini kalau sampah diambil
# nyawa_lolos  = hati berkurang segini kalau sampah lolos
# nyawa_ambil  = hati bertambah segini kalau sampah diambil
# peluang      = persen kemunculan dari seluruh sampah (total harus 100)
jenis_sampah = {
    "botol":   {"poin": 1, "keruh_lolos": 4,  "bersih_ambil": 1,  "nyawa_lolos": 0, "nyawa_ambil": 0,
                "peluang": 50, "lebar": 30, "tinggi": 30,
                "gambar": gambar_sampah,  "warna": (200, 200, 200), "warna_teks": (120, 230, 120)},
    "plastik": {"poin": 2, "keruh_lolos": 5,  "bersih_ambil": 2,  "nyawa_lolos": 0, "nyawa_ambil": 0,
                "peluang": 30, "lebar": 34, "tinggi": 34,
                "gambar": gambar_plastik, "warna": (230, 240, 255), "warna_teks": (140, 200, 255)},
    "ban":     {"poin": 3, "keruh_lolos": 8,  "bersih_ambil": 3,  "nyawa_lolos": 0, "nyawa_ambil": 0,
                "peluang": 15, "lebar": 36, "tinggi": 36,
                "gambar": gambar_ban,     "warna": (40, 40, 40),    "warna_teks": (255, 215, 0)},
    "kabel":   {"poin": 4, "keruh_lolos": 10, "bersih_ambil": 30, "nyawa_lolos": 1, "nyawa_ambil": 1,
                "peluang": 5,  "lebar": 40, "tinggi": 40,
                "gambar": gambar_kabel,   "warna": (60, 60, 60),    "warna_teks": (255, 170, 40)},
}

##variabel challenge
level = 1
naik_level_tiap = 20     # tiap 20 detik level naik, arus makin deras
level_maks = 3           # level tertinggi
bonus_arus = 0           # tambahan kecepatan arus sesuai level
lama_macet = 600         # perahu macet 0,6 detik (600 milidetik) kalau tabrak kayu
macet_sampai = 0
pesan = ""               # pesan sementara di tengah layar (misalnya "LEVEL 2!")
pesan_sampai = 0
legendary_sampai = 0     # banner LEGENDARY tampil sampai waktu ini
emas_sampai = 0          # layar berkilau emas sampai waktu ini
jumlah_kabel = 0         # berapa kali dapat kabel LEGENDARY

##variabel combo
combo = 0                # berapa sampah diambil berturut-turut
combo_sampai = 0         # combo putus kalau lewat waktu ini
combo_jeda = 2000        # jeda maksimal antar sampah supaya combo lanjut (milidetik)
combo_x2 = 3             # combo ke-3 dan seterusnya poin x2
combo_x3 = 6             # combo ke-6 dan seterusnya poin x3
combo_terbaik = 0

##variabel power-up (item langka yang ikut hanyut)
jeda_powerup_awal = 10000    # power-up pertama muncul setelah 10 detik
jeda_powerup_min = 14000     # lalu muncul lagi tiap 14-20 detik
jeda_powerup_maks = 20000
jarak_magnet = 130           # magnet menarik sampah dalam jarak segini
tarikan_magnet = 3           # kecepatan tarikan
jaring_tambah = (50, 40)     # jaring lebar: area ambil bertambah (lebar, tinggi)
jenis_powerup = {
    "magnet":  {"nama": "MAGNET",  "lama": 6000, "warna": (230, 80, 80)},
    "perisai": {"nama": "PERISAI", "lama": 6000, "warna": (80, 150, 255)},
    "jaring":  {"nama": "JARING",  "lama": 8000, "warna": (70, 190, 100)},
}
aktif_sampai = {"magnet": 0, "perisai": 0, "jaring": 0}   # power-up aktif sampai waktu ini
powerup_berikut = 0

##variabel bos (Gunung Sampah muncul di level terakhir)
bos_hp_maks = 6          # berapa kali harus ditabrak sampai hancur
bos_poin = 30            # poin kalau bos hancur
bos_poin_pukul = 2       # poin tiap pukulan
bos_jeda_pukul = 300     # jeda antar pukulan (milidetik)
bos_nyawa_lolos = 2      # hati berkurang kalau bos lolos
bos_sudah = False        # bos hanya muncul sekali tiap permainan
bos_pukul_sampai = 0

##fakta lingkungan (muncul satu di layar akhir)
fakta_lingkungan = [
    "Botol plastik bisa butuh ratusan tahun untuk terurai di alam.",
    "Kantong plastik sering dikira ubur-ubur oleh penyu, lalu termakan.",
    "Ban bekas bisa menampung air hujan dan jadi sarang nyamuk.",
    "Kabel dan limbah elektronik mengandung logam berat yang mencemari air.",
    "Sungai yang bersih jadi rumah bagi banyak ikan dan tumbuhan air.",
    "Membuang sampah pada tempatnya mencegah saluran air tersumbat dan banjir.",
    "Mendaur ulang botol plastik mengurangi sampah dan menghemat energi.",
    "Sampah di sungai akhirnya terbawa arus sampai ke laut.",
]
fakta_akhir = ""

##variabel efek (biar tampilan lebih hidup)
geser_latar = 0          # posisi latar sungai yang terus mengalir
partikel = []            # percikan air saat ambil sampah
teks_melayang = []       # tulisan "+1", "+3" yang naik lalu hilang
goyang_sampai = 0        # layar bergetar sampai waktu ini
kedip_sampai = 0         # layar berkedip merah sampai waktu ini

##variabel waktu
waktu_main = 60          # lama permainan dalam detik (1 menit)
sisa_waktu = waktu_main
bintang_1 = 0.5          # 1 bintang kalau poin >= 50% target
bintang_2 = 0.75         # 2 bintang kalau poin >= 75% target (3 bintang kalau 100% target)

##scene
# SCALED = game diperbesar otomatis, FULLSCREEN = layar penuh
scene = pygame.display.set_mode((lebar_scene, tinggi_scene), pygame.SCALED | pygame.FULLSCREEN)
pygame.display.set_caption(judul_scene)
fps = pygame.time.Clock()

def cari_file(nama_file):
    # cari file di folder kerja, folder game, atau subfolder "gambar"
    # nama juga dicoba dengan akhiran .mp4 (kadang file unduhan berubah nama jadi botol.png.mp4)
    # dan nama cadangan (botol.png juga boleh bernama sampah.png)
    daftar_nama = [nama_file, nama_file + ".mp4"]
    for nama_lain in nama_cadangan.get(nama_file, []):
        daftar_nama += [nama_lain, nama_lain + ".mp4"]
    for nama in daftar_nama:
        for lokasi in (nama, os.path.join(folder_game, nama), os.path.join(folder_game, "gambar", nama)):
            if os.path.isfile(lokasi):
                return lokasi
    return nama_file

def kecilkan(gambar, lebar, tinggi, tebal=1):
    # mengecilkan gambar dengan halus (tidak pecah) + bayangan lembut di bawahnya supaya objek jelas di atas air
    # (bukan garis hitam: gambar asli tetap terlihat penuh warna). Ukuran akhir tetap lebar x tinggi.
    isi = pygame.transform.smoothscale(gambar, (lebar - 2 * tebal, tinggi - 2 * tebal))
    bayang = pygame.mask.from_surface(isi, 40).to_surface(setcolor=(5, 25, 60, 150), unsetcolor=(0, 0, 0, 0))
    kecil = pygame.transform.smoothscale(bayang, (max(1, bayang.get_width() // 2), max(1, bayang.get_height() // 2)))
    bayang = pygame.transform.smoothscale(kecil, bayang.get_size())      # dikecilkan lalu dibesarkan = kabur
    hasil = pygame.Surface((lebar, tinggi), pygame.SRCALPHA)
    hasil.blit(bayang, (tebal, tebal + 1))
    hasil.blit(bayang, (tebal, tebal + 1))
    hasil.blit(isi, (tebal, tebal))
    return hasil

def muat_gambar(nama_file, lebar, tinggi, warna_cadangan):
    # kalau gambar ada, pakai gambar; kalau tidak ada, pakai bentuk bulat berwarna
    try:
        gambar = pygame.image.load(cari_file(nama_file)).convert_alpha()
        return kecilkan(gambar, lebar, tinggi)
    except (pygame.error, FileNotFoundError):
        gambar = pygame.Surface((lebar, tinggi), pygame.SRCALPHA)
        pygame.draw.ellipse(gambar, warna_cadangan, (0, 0, lebar, tinggi))
        return gambar

def muat_gambar_opsional(nama_file, lebar, tinggi):
    # untuk gambar tambahan: kalau file tidak ada, hasilnya None (nanti dipakai gambar biasa)
    try:
        gambar = pygame.image.load(cari_file(nama_file)).convert_alpha()
        return kecilkan(gambar, lebar, tinggi)
    except (pygame.error, FileNotFoundError):
        return None

def buat_bayangan(lebar, tinggi):
    # bayangan di bawah benda supaya terlihat mengambang
    bayangan = pygame.Surface((lebar, tinggi // 2), pygame.SRCALPHA)
    pygame.draw.ellipse(bayangan, (0, 0, 40, 50), (0, 0, lebar, tinggi // 2))
    return bayangan

try:
    belakang = pygame.transform.scale(pygame.image.load(cari_file(gambar_belakang)).convert(),
                (lebar_scene, tinggi_scene))
except (pygame.error, FileNotFoundError):
    belakang = None

##musik (opsional)
try:
    pygame.mixer.init()
except pygame.error:
    print("Mixer suara tidak bisa dibuka, game jalan tanpa suara")
try:
    pygame.mixer.music.load(cari_file(lagu_belakang))
    pygame.mixer.music.set_volume(0.5)
    pygame.mixer.music.play(-1)
except (pygame.error, FileNotFoundError):
    pass

##efek suara (opsional)
# kalau file suara tidak ada / tidak bisa dibaca, game membuat suara sederhana sendiri lewat kode
def buat_nada(f0, f1, detik, volume=0.5, bentuk="sin", jatuh=3.0):
    # satu nada yang frekuensinya naik/turun dari f0 ke f1, lalu mengecil pelan-pelan
    laju, saluran = pygame.mixer.get_init()[0], pygame.mixer.get_init()[2]
    jumlah = int(laju * detik)
    data = bytearray()
    fase = 0.0
    for i in range(jumlah):
        t = i / jumlah
        fase += 2 * math.pi * (f0 + (f1 - f0) * t) / laju
        if bentuk == "saw":
            nilai = 2 * ((fase / (2 * math.pi)) % 1) - 1
        elif bentuk == "harm":
            nilai = math.sin(fase) + 0.4 * math.sin(2 * fase)
        else:
            nilai = math.sin(fase)
        nilai = nilai * volume * (1 - t) ** jatuh * min(1, i / 100)
        nilai = int(max(-1, min(1, nilai)) * 30000)
        for k in range(saluran):
            data += nilai.to_bytes(2, "little", signed=True)
    return data

def buat_suara_bawaan(kunci):
    # resep suara bawaan untuk tiap efek
    if kunci == "ambil":
        data = buat_nada(600, 950, 0.13, 0.5)
    elif kunci == "kena":
        data = buat_nada(160, 80, 0.28, 0.5, "saw", 1.5)
    elif kunci == "powerup":
        data = buat_nada(400, 1300, 0.32, 0.45, "sin", 1.2)
    elif kunci == "legendary":
        data = bytearray()
        for f in (523, 659, 784, 1047):
            data += buat_nada(f, f, 0.11, 0.45, "harm", 1.0)
        data += buat_nada(1047, 1047, 0.4, 0.45, "harm", 2.0)
    else:
        data = buat_nada(90, 50, 0.22, 0.8, "sin", 2.0)
    return pygame.mixer.Sound(buffer=bytes(data))

suara = {}
suara_hilang = []        # suara yang tidak berhasil dimuat dari file (diganti suara bawaan)
for kunci, nama_file in nama_suara.items():
    suara[kunci] = None
    # cari di folder kerja, folder game, atau subfolder "suara"
    # nama file juga dicoba dengan akhiran .mp4 (kadang file unduhan berubah nama jadi suara_ambil.wav.mp4)
    daftar_lokasi = []
    for nama_coba in (nama_file, nama_file + ".mp4"):
        daftar_lokasi += [nama_coba, os.path.join(folder_game, nama_coba), os.path.join(folder_game, "suara", nama_coba)]
    for lokasi in daftar_lokasi:
        try:
            suara[kunci] = pygame.mixer.Sound(lokasi)
            break
        except (pygame.error, FileNotFoundError):
            pass
    if suara[kunci] is None:
        suara_hilang.append(nama_file)
        try:
            suara[kunci] = buat_suara_bawaan(kunci)      # suara cadangan buatan kode
        except (pygame.error, TypeError):
            suara[kunci] = None                          # mixer mati: game jalan tanpa suara
    if suara[kunci]:
        suara[kunci].set_volume(1.0)
if suara_hilang:
    print("File suara tidak terbaca, dipakai suara bawaan:", ", ".join(suara_hilang))

def bunyi(kunci):
    # mainkan efek suara kalau filenya ada
    if suara.get(kunci):
        suara[kunci].play()          # play() otomatis memakai channel yang kosong

##tulisan
pygame.font.init()
font_judul = pygame.font.Font(None, 72)
font_judul_besar = pygame.font.Font(None, 80)   # untuk judul di layar awal
font_besar = pygame.font.Font(None, 44)
font_sedang = pygame.font.Font(None, 28)
font_kecil = pygame.font.Font(None, 22)
warna_tulisan = (255, 255, 255)
warna_menang = (255, 215, 0)
warna_kalah = (255, 90, 90)
warna_hijau = (120, 230, 120)

##gambar tiap jenis sampah + undian jenis
gambar_jenis = {}
bayangan_jenis = {}
for nama, data in jenis_sampah.items():
    gambar_jenis[nama] = muat_gambar(data["gambar"], data["lebar"], data["tinggi"], data["warna"])
    bayangan_jenis[nama] = buat_bayangan(data["lebar"], data["tinggi"])

def undi_jenis():
    # undi jenis sampah sesuai peluang (kabel = 5% dari seluruh sampah)
    nama = list(jenis_sampah.keys())
    peluang = [jenis_sampah[n]["peluang"] for n in nama]
    return random.choices(nama, weights=peluang)[0]

def buat_ikon_powerup(jenis):
    # ikon power-up digambar dengan kode (tidak perlu file gambar)
    ikon = pygame.Surface((34, 34), pygame.SRCALPHA)
    pygame.draw.circle(ikon, jenis_powerup[jenis]["warna"], (17, 17), 16)
    pygame.draw.circle(ikon, (255, 255, 255), (17, 17), 16, 2)
    putih = (255, 255, 255)
    if jenis == "magnet":
        pygame.draw.rect(ikon, putih, (9, 8, 6, 14))
        pygame.draw.rect(ikon, putih, (19, 8, 6, 14))
        pygame.draw.rect(ikon, putih, (9, 20, 16, 6))
        pygame.draw.rect(ikon, (60, 60, 60), (9, 8, 6, 4))
        pygame.draw.rect(ikon, (60, 60, 60), (19, 8, 6, 4))
    elif jenis == "perisai":
        pygame.draw.polygon(ikon, putih, [(17, 7), (26, 10), (25, 20), (17, 28), (9, 20), (8, 10)])
    else:
        for i in range(3):
            pygame.draw.line(ikon, putih, (9, 11 + i * 6), (25, 11 + i * 6), 2)
            pygame.draw.line(ikon, putih, (11 + i * 6, 9), (11 + i * 6, 25), 2)
    return ikon

gambar_powerup = {}
for nama in jenis_powerup:
    gambar_powerup[nama] = buat_ikon_powerup(nama)

def buat_gambar_bos():
    # Gunung Sampah: tumpukan sampah besar, digambar dengan kode
    g = pygame.Surface((110, 76), pygame.SRCALPHA)
    pygame.draw.ellipse(g, (70, 52, 38), (0, 26, 110, 50))
    pygame.draw.ellipse(g, (115, 115, 125), (10, 12, 90, 44))
    pygame.draw.circle(g, (230, 240, 255), (32, 24), 15)
    pygame.draw.circle(g, (120, 170, 230), (60, 17), 13)
    pygame.draw.circle(g, (200, 200, 210), (84, 28), 14)
    pygame.draw.circle(g, (30, 30, 30), (24, 50), 13, 5)
    pygame.draw.circle(g, (30, 30, 30), (62, 52), 11, 4)
    pygame.draw.circle(g, (255, 150, 30), (90, 52), 10, 3)
    pygame.draw.polygon(g, (240, 240, 240), [(46, 8), (52, 4), (57, 12), (51, 16)])
    pygame.draw.rect(g, (230, 60, 60), (40, 36, 16, 5))
    return g

##class
class GameSprite(pygame.sprite.Sprite):
    def __init__(self, gambar, x, y, speed, lebar, tinggi, warna_cadangan):
        super().__init__()
        self.tinggi = tinggi
        self.lebar = lebar
        self.image = muat_gambar(gambar, lebar, tinggi, warna_cadangan)
        self.speed = speed
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y
        self.bayangan = buat_bayangan(lebar, tinggi)
    def tampil(self):
        scene.blit(self.bayangan, (self.rect.x + 4, self.rect.bottom - self.tinggi // 4 + 2))
        scene.blit(self.image, (self.rect.x, self.rect.y))

class Perahu(GameSprite):
    image_ambil = None       # gambar laki-laki membungkuk mengambil sampah
    ambil_sampai = 0         # tampil sampai waktu ini
    def gerak(self):
        # perahu bergerak dengan panah, tidak boleh naik ke tanah
        tombol = pygame.key.get_pressed()
        if tombol[pygame.K_LEFT] and self.rect.left > lebar_tepi:
            self.rect.x -= self.speed
        if tombol[pygame.K_RIGHT] and self.rect.right < lebar_scene - lebar_tepi:
            self.rect.x += self.speed
        if tombol[pygame.K_UP] and self.rect.top > 60:
            self.rect.y -= self.speed
        if tombol[pygame.K_DOWN] and self.rect.bottom < tinggi_scene:
            self.rect.y += self.speed
        self.jaga_batas()
    def jaga_batas(self):
        # perahu tidak boleh masuk ke tanah atau keluar layar
        self.rect.left = max(self.rect.left, lebar_tepi)
        self.rect.right = min(self.rect.right, lebar_scene - lebar_tepi)
        self.rect.top = max(self.rect.top, 60)
        self.rect.bottom = min(self.rect.bottom, tinggi_scene)
    def tampil(self):
        # perahu bergoyang naik-turun pelan seperti di atas air
        goyang = math.sin(pygame.time.get_ticks() / 200) * 2
        # buih air di belakang perahu
        for i in range(3):
            pygame.draw.circle(scene, (220, 240, 255), (self.rect.centerx + random.randint(-12, 12),
                               self.rect.bottom + random.randint(0, 8)), random.randint(2, 4))
        scene.blit(self.bayangan, (self.rect.x + 5, self.rect.bottom - self.tinggi // 4 + 2))
        gambar = self.image
        if self.image_ambil and pygame.time.get_ticks() < self.ambil_sampai:
            gambar = self.image_ambil
        if pygame.time.get_ticks() < kebal_sampai and (pygame.time.get_ticks() // 100) % 2 == 0:
            return          # perahu berkedip saat kebal
        scene.blit(gambar, (self.rect.x, self.rect.y + goyang))

class Hanyut(GameSprite):
    # benda yang hanyut terbawa arus dari atas ke bawah (sampah, ikan, ban, kayu)
    def mulai_lagi(self):
        self.rect.x = random.randint(lebar_tepi, lebar_scene - lebar_tepi - self.lebar)
        self.rect.y = random.randint(-300, -self.tinggi)
        self.speed = random.randint(kecepatan_arus, kecepatan_arus + 2) + bonus_arus
    def hanyut(self):
        self.rect.y += self.speed

class Sampah(Hanyut):
    # sampah dengan jenis acak: botol, plastik, ban, atau kabel (LEGENDARY)
    def __init__(self):
        super().__init__(gambar_sampah, 0, 0, kecepatan_arus, 30, 30, (200, 200, 200))
        self.jenis = "botol"
    def mulai_lagi(self):
        self.jenis = undi_jenis()
        data = jenis_sampah[self.jenis]
        self.image = gambar_jenis[self.jenis]
        self.bayangan = bayangan_jenis[self.jenis]
        self.lebar = data["lebar"]
        self.tinggi = data["tinggi"]
        self.rect = self.image.get_rect()
        super().mulai_lagi()
    def tampil(self):
        if self.jenis == "kabel":
            # kabel LEGENDARY bercahaya emas supaya mudah dikenali
            radius = int(self.lebar * 0.8 + 3 * math.sin(pygame.time.get_ticks() / 150))
            sinar = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
            pygame.draw.circle(sinar, (255, 215, 0, 80), (radius, radius), radius)
            pygame.draw.circle(sinar, (255, 235, 120, 110), (radius, radius), radius * 2 // 3)
            scene.blit(sinar, (self.rect.centerx - radius, self.rect.centery - radius))
        super().tampil()

class PowerUp(Hanyut):
    # item langka: magnet, perisai, atau jaring lebar
    def __init__(self):
        pygame.sprite.Sprite.__init__(self)
        self.lebar = 34
        self.tinggi = 34
        self.speed = kecepatan_arus
        self.jenis = "magnet"
        self.aktif = False
        self.image = gambar_powerup["magnet"]
        self.rect = self.image.get_rect()
        self.rect.y = -5000
        self.bayangan = buat_bayangan(34, 34)
    def muncul(self):
        self.jenis = random.choice(list(jenis_powerup.keys()))
        self.image = gambar_powerup[self.jenis]
        self.aktif = True
        self.mulai_lagi()

class Bos(Hanyut):
    # Gunung Sampah: besar, lambat, harus ditabrak beberapa kali sampai hancur
    def __init__(self):
        pygame.sprite.Sprite.__init__(self)
        self.lebar = 110
        self.tinggi = 76
        self.speed = 1
        self.image = buat_gambar_bos()
        self.rect = self.image.get_rect()
        self.rect.y = -5000
        self.bayangan = buat_bayangan(110, 76)
        self.aktif = False
        self.hp = bos_hp_maks
        self.x_dasar = 0
    def muncul(self):
        self.aktif = True
        self.hp = bos_hp_maks
        self.x_dasar = (lebar_scene - self.lebar) // 2
        self.rect.x = self.x_dasar
        self.rect.y = -self.tinggi
    def gerak(self, sekarang):
        # turun pelan sambil bergoyang ke kiri-kanan
        self.rect.y += self.speed
        self.rect.x = int(self.x_dasar + math.sin(sekarang / 700) * 50)
        self.rect.left = max(self.rect.left, lebar_tepi)
        self.rect.right = min(self.rect.right, lebar_scene - lebar_tepi)
    def tampil(self):
        super().tampil()
        # bar nyawa bos di bawah gambarnya
        x = self.rect.x + 10
        y = self.rect.bottom + 4
        pygame.draw.rect(scene, (50, 50, 50), (x, y, 90, 8), border_radius=4)
        isi = int(90 * max(self.hp, 0) / bos_hp_maks)
        if isi > 0:
            pygame.draw.rect(scene, (230, 60, 60), (x, y, isi, 8), border_radius=4)
        pygame.draw.rect(scene, (255, 255, 255), (x, y, 90, 8), 1, border_radius=4)

##sprite
perahu = Perahu(gambar_perahu, lebar_scene // 2 - 28, tinggi_scene - 90, 4, 56, 68, (150, 90, 40))
perahu.image_ambil = muat_gambar_opsional(gambar_perahu_ambil, 56, 68)

grup_sampah = pygame.sprite.Group()
for i in range(jumlah_sampah):
    sampah = Sampah()
    sampah.mulai_lagi()
    grup_sampah.add(sampah)

semua_ikan = []          # ada 3 ikan siap pakai, yang dipakai sesuai tingkat kesulitan
for i in range(3):
    ikan = Hanyut(gambar_ikan, 0, 0, kecepatan_arus, 40, 25, (255, 140, 0))
    ikan.mulai_lagi()
    semua_ikan.append(ikan)
grup_ikan = pygame.sprite.Group()

kayu = Hanyut(gambar_kayu, 0, 0, kecepatan_arus, 80, 22, (120, 75, 35))
kayu.mulai_lagi()
kayu.rect.y -= jeda_kayu

powerup = PowerUp()
bos = Bos()

ikon_sampah = pygame.transform.smoothscale(gambar_jenis["botol"], (22, 22))

##fungsi
def terapkan_tingkat():
    # pasang angka kesulitan sesuai tingkat yang dipilih
    global target_skor, nyawa_awal, jumlah_ikan, jeda_kayu
    data = tingkat[tingkat_pilihan]
    target_skor = data["target"]
    nyawa_awal = data["nyawa"]
    jumlah_ikan = data["ikan"]
    jeda_kayu = data["jeda_kayu"]
    grup_ikan.empty()
    for i in range(jumlah_ikan):
        grup_ikan.add(semua_ikan[i])

terapkan_tingkat()

def mulai_permainan():
    # semua kembali ke awal (dipakai saat mulai dan saat tekan R)
    global skor, nyawa, keruh, hasil, waktu_mulai, GAME_FINISH, GAME_MULAI
    global level, bonus_arus, macet_sampai, pesan, pesan_sampai
    global legendary_sampai, emas_sampai, jumlah_kabel
    global combo, combo_sampai, combo_terbaik, powerup_berikut, bos_sudah, bos_pukul_sampai, fakta_akhir, kebal_sampai
    terapkan_tingkat()
    kebal_sampai = 0
    skor = 0
    nyawa = nyawa_awal
    keruh = 0
    hasil = ""
    level = 1
    bonus_arus = 0
    macet_sampai = 0
    pesan = ""
    pesan_sampai = 0
    legendary_sampai = 0
    emas_sampai = 0
    jumlah_kabel = 0
    combo = 0
    combo_sampai = 0
    combo_terbaik = 0
    bos_sudah = False
    bos_pukul_sampai = 0
    fakta_akhir = ""
    for nama in aktif_sampai:
        aktif_sampai[nama] = 0
    powerup.aktif = False
    bos.aktif = False
    perahu.ambil_sampai = 0
    partikel.clear()
    teks_melayang.clear()
    perahu.rect.x = lebar_scene // 2 - 28
    perahu.rect.y = tinggi_scene - 90
    for benda in grup_sampah:
        benda.mulai_lagi()
    for benda in grup_ikan:
        benda.mulai_lagi()
    kayu.mulai_lagi()
    kayu.rect.y -= jeda_kayu
    waktu_mulai = pygame.time.get_ticks()
    powerup_berikut = waktu_mulai + jeda_powerup_awal
    GAME_MULAI = True
    GAME_FINISH = False

def selesai(hasil_akhir):
    # permainan berakhir, pilih satu fakta lingkungan untuk layar akhir
    global hasil, GAME_FINISH, fakta_akhir
    hasil = hasil_akhir
    GAME_FINISH = True
    fakta_akhir = random.choice(fakta_lingkungan)

def pengali_combo():
    # poin dikali 1, 2, atau 3 sesuai combo
    if combo >= combo_x3:
        return 3
    if combo >= combo_x2:
        return 2
    return 1

def area_ambil():
    # area perahu untuk mengambil sampah (lebih lebar kalau jaring aktif)
    if pygame.time.get_ticks() < aktif_sampai["jaring"]:
        return perahu.rect.inflate(jaring_tambah[0], jaring_tambah[1])
    return perahu.rect

def kena_ambil(perahu_sprite, benda):
    return area_ambil().colliderect(benda.rect)

def kurangi_nyawa(jumlah, sekarang):
    # hati berkurang, layar berkedip merah dan bergetar
    global nyawa, kedip_sampai, goyang_sampai, kebal_sampai
    nyawa -= jumlah
    kebal_sampai = sekarang + kebal_lama
    kedip_sampai = sekarang + 200
    goyang_sampai = sekarang + 250
    bunyi("kena")

def ambil_sampah(benda, sekarang):
    # semua yang terjadi saat sampah diambil: poin, combo, air jernih, hati, efek
    global skor, nyawa, keruh, combo, combo_sampai, combo_terbaik
    global legendary_sampai, emas_sampai, jumlah_kabel, pesan, pesan_sampai
    data = jenis_sampah[benda.jenis]
    combo += 1
    combo_sampai = sekarang + combo_jeda
    combo_terbaik = max(combo_terbaik, combo)
    pengali = pengali_combo()
    dapat = data["poin"] * pengali
    skor += dapat
    keruh = max(0, keruh - data["bersih_ambil"])
    nyawa = min(nyawa_awal, nyawa + data["nyawa_ambil"])
    perahu.ambil_sampai = sekarang + 250          # laki-laki membungkuk mengambil sampah
    percikan(benda.rect.centerx, benda.rect.centery, (210, 240, 255))
    teks = "+" + str(dapat)
    if pengali > 1:
        teks += " x" + str(pengali)
    tambah_teks(teks, benda.rect.centerx, benda.rect.y, data["warna_teks"])
    bunyi("ambil")
    if benda.jenis == "ban":
        pesan = "Ban bekas diangkut!"
        pesan_sampai = sekarang + 800
    if benda.jenis == "kabel":
        # dapat kabel = LEGENDARY!
        jumlah_kabel += 1
        legendary_sampai = sekarang + 1800
        emas_sampai = sekarang + 300
        for i in range(3):
            percikan(benda.rect.centerx, benda.rect.centery, (255, 215, 0))
        bunyi("legendary")
    benda.mulai_lagi()

def gambar_sungai():
    # latar digambar 2 kali bersambung, lalu digeser ke bawah = sungai mengalir
    if belakang:
        scene.blit(belakang, (0, geser_latar))
        scene.blit(belakang, (0, geser_latar - tinggi_scene))
    else:
        scene.fill(warna_sungai)
        pygame.draw.rect(scene, warna_tepi, (0, 0, lebar_tepi, tinggi_scene))
        pygame.draw.rect(scene, warna_tepi, (lebar_scene - lebar_tepi, 0, lebar_tepi, tinggi_scene))

def gambar_air_keruh():
    # makin banyak sampah lolos, air sungai makin cokelat dan gelap
    if keruh <= 0:
        return
    lapisan = pygame.Surface((lebar_sungai, tinggi_scene), pygame.SRCALPHA)
    lapisan.fill((90, 70, 25, int(min(keruh, 100) * 1.1)))
    scene.blit(lapisan, (lebar_tepi, 0))

def tulis(teks, font, warna, x, y, tengah=False):
    # tulisan dengan bayangan hitam supaya jelas di atas latar apa pun
    bayang = font.render(teks, True, (0, 0, 0))
    gambar_teks = font.render(teks, True, warna)
    if tengah:
        x = x - gambar_teks.get_width() / 2
    scene.blit(bayang, (x + 2, y + 2))
    scene.blit(gambar_teks, (x, y))

def bungkus_teks(teks, font, lebar_maks):
    # pecah kalimat panjang jadi beberapa baris supaya muat
    baris = []
    baris_ini = ""
    for kata in teks.split(" "):
        coba = (baris_ini + " " + kata).strip()
        if font.size(coba)[0] <= lebar_maks:
            baris_ini = coba
        else:
            baris.append(baris_ini)
            baris_ini = kata
    baris.append(baris_ini)
    return baris

def kotak_transparan(x, y, lebar, tinggi, gelap=160):
    kotak = pygame.Surface((lebar, tinggi), pygame.SRCALPHA)
    pygame.draw.rect(kotak, (0, 0, 0, gelap), (0, 0, lebar, tinggi), border_radius=14)
    scene.blit(kotak, (x, y))

def gambar_bintang(x, y, ukuran, menyala):
    titik = []
    for i in range(10):
        sudut = math.pi / 2 + i * math.pi / 5
        r = ukuran if i % 2 == 0 else ukuran * 0.45
        titik.append((x + r * math.cos(sudut), y - r * math.sin(sudut)))
    warna = (255, 210, 40) if menyala else (120, 120, 130)
    pygame.draw.polygon(scene, warna, titik)
    pygame.draw.polygon(scene, (60, 40, 0), titik, 2)

def gambar_hati(x, y, ukuran, penuh):
    # hati digambar dari dua lingkaran dan satu segitiga (x, y = titik tengah)
    warna = (240, 60, 80) if penuh else (85, 65, 75)
    r = ukuran / 2
    pygame.draw.circle(scene, warna, (int(x - r * 0.5), int(y - r * 0.2)), int(r * 0.58))
    pygame.draw.circle(scene, warna, (int(x + r * 0.5), int(y - r * 0.2)), int(r * 0.58))
    pygame.draw.polygon(scene, warna, [(x - r * 1.03, y - r * 0.02), (x + r * 1.03, y - r * 0.02), (x, y + r * 1.0)])
    if penuh:
        pygame.draw.circle(scene, (255, 170, 180), (int(x - r * 0.62), int(y - r * 0.35)), max(1, int(r * 0.18)))

def percikan(x, y, warna):
    # buat beberapa titik kecil yang terlempar ke segala arah
    for i in range(14):
        partikel.append([x, y, random.uniform(-3, 3), random.uniform(-4, 1), 30, warna])

def tambah_teks(teks, x, y, warna):
    teks_melayang.append([teks, x, y, 45, warna])

def gambar_efek():
    # gerakkan dan gambar percikan
    for p in partikel[:]:
        p[0] += p[2]
        p[1] += p[3]
        p[3] += 0.2          # jatuh karena gravitasi
        p[4] -= 1            # umur berkurang
        if p[4] <= 0:
            partikel.remove(p)
        else:
            pygame.draw.circle(scene, p[5], (int(p[0]), int(p[1])), max(1, p[4] // 8))
    # gerakkan dan gambar tulisan melayang
    for t in teks_melayang[:]:
        t[2] -= 1            # naik ke atas
        t[3] -= 1
        if t[3] <= 0:
            teks_melayang.remove(t)
        else:
            tulis(t[0], font_sedang, t[4], t[1], t[2], tengah=True)

def gambar_efek_powerup(sekarang):
    # lingkaran di sekitar perahu sesuai power-up yang aktif
    cx, cy = perahu.rect.center
    if sekarang < aktif_sampai["magnet"]:
        lapis = pygame.Surface((jarak_magnet * 2, jarak_magnet * 2), pygame.SRCALPHA)
        pygame.draw.circle(lapis, (230, 80, 80, 28), (jarak_magnet, jarak_magnet), jarak_magnet)
        pygame.draw.circle(lapis, (230, 80, 80, 110), (jarak_magnet, jarak_magnet), jarak_magnet, 2)
        scene.blit(lapis, (cx - jarak_magnet, cy - jarak_magnet))
    if sekarang < aktif_sampai["perisai"]:
        lapis = pygame.Surface((100, 100), pygame.SRCALPHA)
        pygame.draw.circle(lapis, (80, 150, 255, 45), (50, 50), 46)
        pygame.draw.circle(lapis, (170, 210, 255, 190), (50, 50), 46, 3)
        scene.blit(lapis, (cx - 50, cy - 50))
    if sekarang < aktif_sampai["jaring"]:
        area = area_ambil()
        lapis = pygame.Surface((area.width, area.height), pygame.SRCALPHA)
        pygame.draw.rect(lapis, (70, 190, 100, 40), (0, 0, area.width, area.height), border_radius=10)
        pygame.draw.rect(lapis, (120, 255, 150, 170), (0, 0, area.width, area.height), 2, border_radius=10)
        scene.blit(lapis, (area.x, area.y))

def gambar_panel():
    # panel atas: skor, nyawa (hati), combo, level, waktu
    kotak_transparan(10, 6, lebar_scene - 20, 46)
    scene.blit(ikon_sampah, (24, 17))
    tulis(str(skor), font_besar, warna_tulisan, 52, 14)
    tulis("/" + str(target_skor), font_sedang, (200, 200, 200), 52 + font_besar.size(str(skor))[0] + 4, 22)

    # hati = sisa nyawa
    tulis("Nyawa", font_kecil, warna_tulisan, 180, 10)
    for i in range(nyawa_awal):
        gambar_hati(190 + i * 22, 36, 17, i < nyawa)

    # combo (muncul kalau sudah 2 sampah berturut-turut)
    if combo >= 2 and pygame.time.get_ticks() < combo_sampai:
        teks_combo = "COMBO " + str(combo)
        if pengali_combo() > 1:
            teks_combo += "  x" + str(pengali_combo())
        tulis(teks_combo, font_sedang, warna_menang, 352, 10)
        sisa = (combo_sampai - pygame.time.get_ticks()) / combo_jeda
        pygame.draw.rect(scene, (60, 60, 60), (352, 34, 130, 6), border_radius=3)
        pygame.draw.rect(scene, warna_menang, (352, 34, int(130 * max(0, min(1, sisa))), 6), border_radius=3)

    # lencana level
    pygame.draw.rect(scene, (255, 190, 30), (500, 14, 104, 30), border_radius=15)
    teks_level = font_sedang.render("LEVEL " + str(level), True, (60, 30, 0))
    scene.blit(teks_level, (552 - teks_level.get_width() / 2, 20))

    # waktu, merah kalau tinggal 5 detik
    warna_waktu = warna_kalah if sisa_waktu <= 5 else warna_tulisan
    tulis(str(sisa_waktu), font_besar, warna_waktu, 650, 14)
    pygame.draw.circle(scene, warna_waktu, (630, 29), 10, 2)
    pygame.draw.line(scene, warna_waktu, (630, 29), (630, 22), 2)
    pygame.draw.line(scene, warna_waktu, (630, 29), (635, 29), 2)

def gambar_powerup_aktif(sekarang):
    # daftar power-up yang sedang aktif di bawah panel kiri, dengan sisa waktunya
    y = 60
    for nama, data in jenis_powerup.items():
        sisa = aktif_sampai[nama] - sekarang
        if sisa > 0:
            kotak_transparan(14, y, 130, 22, 170)
            gelap = (data["warna"][0] // 2, data["warna"][1] // 2, data["warna"][2] // 2)
            pygame.draw.rect(scene, gelap, (16, y + 2, int(126 * sisa / data["lama"]), 18), border_radius=6)
            pygame.draw.rect(scene, data["warna"], (14, y, 130, 22), 2, border_radius=8)
            tulis(data["nama"] + " " + str(sisa // 1000 + 1), font_kecil, warna_tulisan, 22, y + 3)
            y += 26

def gambar_legendary(sekarang):
    # banner kecil di bawah panel atas, berdenyut halus supaya tetap terasa istimewa
    denyut = 1 + 0.04 * math.sin(sekarang / 90)
    lebar_kotak = 270
    kiri = lebar_scene // 2 - lebar_kotak // 2
    kotak_transparan(kiri, 60, lebar_kotak, 54, 190)
    pygame.draw.rect(scene, (255, 200, 40), (kiri, 60, lebar_kotak, 54), 2, border_radius=12)
    judul = pygame.transform.rotozoom(font_besar.render("LEGENDARY!", True, (255, 205, 50)), 0, denyut)
    bayang = pygame.transform.rotozoom(font_besar.render("LEGENDARY!", True, (120, 60, 0)), 0, denyut)
    x = lebar_scene / 2 - judul.get_width() / 2
    y = 77 - judul.get_height() / 2
    scene.blit(bayang, (x + 2, y + 2))
    scene.blit(judul, (x, y))
    gambar_bintang(kiri + 20, 78, 10, True)
    gambar_bintang(kiri + lebar_kotak - 20, 78, 10, True)
    tulis("Nyawa +" + str(jenis_sampah["kabel"]["nyawa_ambil"]) + "   Air jernih", font_kecil, (255, 230, 150),
          lebar_scene / 2 + 8, 94, tengah=True)

def huruf_judul(huruf, warna_atas, warna_bawah):
    # satu huruf besar dengan warna bertingkat (atas terang, bawah gelap) dan garis tepi tebal
    dasar = font_judul_besar.render(huruf, True, (255, 255, 255))
    lebar_h, tinggi_h = dasar.get_size()
    warna = pygame.Surface((lebar_h, tinggi_h))
    for baris_y in range(tinggi_h):
        t = baris_y / tinggi_h
        warna.fill(tuple(int(warna_atas[k] + (warna_bawah[k] - warna_atas[k]) * t) for k in range(3)),
                   (0, baris_y, lebar_h, 1))
    dasar.blit(warna, (0, 0), special_flags=pygame.BLEND_RGB_MULT)
    hasil_huruf = pygame.Surface((lebar_h + 12, tinggi_h + 12), pygame.SRCALPHA)
    garis = font_judul_besar.render(huruf, True, (10, 30, 60))
    for dx in range(-4, 5, 2):
        for dy in range(-4, 5, 2):
            hasil_huruf.blit(garis, (6 + dx, 6 + dy))
    hasil_huruf.blit(dasar, (6, 6))
    return hasil_huruf

def tulis_judul(teks, y, warna_atas, warna_bawah, sekarang, geser_fase):
    # huruf-huruf bergelombang naik-turun satu per satu, seperti terapung di air
    daftar = [huruf_judul(h, warna_atas, warna_bawah) for h in teks]
    total = sum(g.get_width() - 14 for g in daftar)
    x = lebar_scene / 2 - total / 2
    for i, g in enumerate(daftar):
        naik = math.sin(sekarang / 280 + i * 0.9 + geser_fase) * 5
        scene.blit(g, (x - 6, y + naik))
        x += g.get_width() - 14

def baris_bantuan(y, label, warna):
    # satu baris berwarna dengan label di kiri (dipakai halaman Cara Bermain)
    kiri = lebar_scene // 2 - 226
    panel = pygame.Surface((452, 56), pygame.SRCALPHA)
    pygame.draw.rect(panel, warna + (150,), (0, 0, 452, 56), border_radius=12)
    pygame.draw.rect(panel, (255, 255, 255, 120), (0, 0, 452, 56), 2, border_radius=12)
    scene.blit(panel, (kiri, y))
    tulis(label, font_sedang, warna_tulisan, kiri + 50, y + 18, tengah=True)
    return kiri

def ikon_bulat(gambar, x, y, ukuran):
    # ikon di dalam lingkaran terang (x, y = titik tengah)
    pygame.draw.circle(scene, (215, 238, 255), (x, y), 22)
    ikon = pygame.transform.smoothscale(gambar, ukuran)
    scene.blit(ikon, (x - ikon.get_width() // 2, y - ikon.get_height() // 2))

def halaman_bantuan():
    # halaman Cara Bermain: gambar dulu, kata seminimal mungkin (tombol H di layar judul)
    tulis("CARA BERMAIN", font_besar, warna_menang, lebar_scene / 2, 26, tengah=True)

    # AMBIL: empat jenis sampah dan poinnya
    kiri = baris_bantuan(62, "AMBIL", (40, 140, 70))
    for i, nama in enumerate(("botol", "plastik", "ban", "kabel")):
        x = kiri + 132 + i * 80
        ikon_bulat(gambar_jenis[nama], x, 90, (28, 28))
        warna_poin = (255, 200, 50) if nama == "kabel" else warna_tulisan
        tulis("+" + str(jenis_sampah[nama]["poin"]), font_sedang, warna_poin, x + 26, 80)

    # HINDARI: ikan (nyawa berkurang) dan kayu (macet)
    kiri = baris_bantuan(124, "HINDARI", (190, 60, 60))
    ikon_bulat(semua_ikan[0].image, kiri + 132, 152, (36, 22))
    gambar_hati(kiri + 192, 150, 20, True)
    tulis("-1", font_sedang, warna_kalah, kiri + 208, 142)
    ikon_bulat(kayu.image, kiri + 292, 152, (36, 14))
    tulis("MACET", font_sedang, warna_tulisan, kiri + 320, 142)

    # BONUS: tiga power-up
    kiri = baris_bantuan(186, "BONUS", (120, 70, 190))
    for i, nama in enumerate(("magnet", "perisai", "jaring")):
        x = kiri + 124 + i * 118
        scene.blit(gambar_powerup[nama], (x - 17, 197))
        tulis(jenis_powerup[nama]["nama"], font_kecil, warna_tulisan, x + 22, 207)

    # COMBO: ambil berturut-turut
    kiri = baris_bantuan(248, "COMBO", (200, 130, 30))
    tulis("3 berturut = x2", font_sedang, warna_tulisan, kiri + 124, 266)
    tulis("6 berturut = x3", font_sedang, warna_menang, kiri + 284, 266)

    tulis("60 detik  |  H = kembali", font_kecil, (225, 225, 225), lebar_scene / 2, 318, tengah=True)

def layar_judul():
    gambar_sungai()
    sekarang = pygame.time.get_ticks()
    kotak_transparan(lebar_scene // 2 - 250, 20, 500, 330, 175)
    pygame.draw.rect(scene, (120, 220, 255), (lebar_scene // 2 - 250, 20, 500, 330), 2, border_radius=14)
    if bantuan:
        halaman_bantuan()
        return
    tulis_judul("RIVER", 16, (190, 245, 255), (40, 150, 235), sekarang, 0)
    tulis_judul("HERO", 66, (255, 245, 150), (255, 150, 30), sekarang, 1.5)
    # garis ombak di bawah judul + kilau berjalan
    for gx in range(lebar_scene // 2 - 150, lebar_scene // 2 + 150, 6):
        gy = 126 + math.sin(sekarang / 250 + gx / 18) * 3
        pygame.draw.circle(scene, (150, 220, 255), (gx, int(gy)), 2)
    kilau_x = lebar_scene // 2 - 150 + (sekarang // 6) % 300
    pygame.draw.circle(scene, (255, 255, 255), (kilau_x, int(126 + math.sin(sekarang / 250 + kilau_x / 18) * 3)), 4)
    tulis("Selamatkan sungai dari sampah!", font_kecil, (255, 255, 255), lebar_scene / 2, 136, tengah=True)
    # satu baris ikon sampah dengan poinnya (menu dibuat sederhana)
    contoh = [(gambar_jenis["botol"], "+1"), (gambar_jenis["plastik"], "+2"),
              (gambar_jenis["ban"], "+3"), (gambar_jenis["kabel"], "+4")]
    for i in range(len(contoh)):
        x = lebar_scene // 2 - 180 + i * 90
        y = 166
        ikon = pygame.transform.smoothscale(contoh[i][0], (26, 26))
        pygame.draw.circle(scene, (210, 235, 255), (x + 20, y + 20), 19)
        scene.blit(ikon, (x + 20 - 13, y + 20 - 13))
        warna_poin = (255, 190, 40) if i == 3 else warna_tulisan
        tulis(contoh[i][1], font_sedang, warna_poin, x + 44, y + 11)
    # pilihan tingkat kesulitan
    for nomor in (1, 2, 3):
        x = lebar_scene // 2 - 120 + (nomor - 1) * 90
        nama_tingkat = str(nomor) + " " + tingkat[nomor]["nama"]
        if nomor == tingkat_pilihan:
            kotak_transparan(x - 8, 224, font_kecil.size(nama_tingkat)[0] + 16, 24, 200)
            tulis(nama_tingkat, font_kecil, warna_menang, x, 228)
        else:
            tulis(nama_tingkat, font_kecil, (150, 150, 150), x, 228)
    tulis("Target " + str(target_skor) + " poin, nyawa " + str(nyawa_awal), font_kecil, warna_tulisan,
          lebar_scene / 2, 258, tengah=True)
    if (pygame.time.get_ticks() // 500) % 2 == 0:     # tulisan berkedip
        tulis("Tekan SPASI untuk mulai", font_sedang, warna_menang, lebar_scene / 2, 288, tengah=True)
    tulis("Panah = gerak    H = cara main    F = layar penuh", font_kecil, (220, 220, 220), lebar_scene / 2, 324, tengah=True)

##cerita pembuka
def siapkan_gambar_cerita():
    # gambar besar untuk cerita (kalau file tidak ada, dipakai bentuk bulat berwarna)
    gambar = {
        "botol": muat_gambar(gambar_sampah, 56, 56, (200, 200, 220)),
        "plastik": muat_gambar(gambar_plastik, 56, 56, (230, 230, 240)),
        "ban": muat_gambar(gambar_ban, 56, 56, (50, 50, 55)),
        "kabel": muat_gambar(gambar_kabel, 56, 56, (255, 140, 30)),
        "ikan": muat_gambar(gambar_ikan, 80, 50, (255, 140, 0)),
        "perahu": muat_gambar(gambar_perahu, 84, 102, (150, 90, 40)),
    }
    gambar["ikan_pucat"] = gambar["ikan"].copy()
    gambar["ikan_pucat"].fill((120, 135, 150, 255), special_flags=pygame.BLEND_RGBA_MULT)   # ikan sakit = pucat
    return gambar

gambar_cerita = siapkan_gambar_cerita()
# posisi sampah di adegan cerita: (jenis, geser x dari tengah, y)
sampah_cerita = [("botol", -100, 50), ("plastik", 100, 100), ("ban", 0, 45), ("kabel", -100, 130),
                 ("botol", 100, 175), ("plastik", -100, 200), ("ban", 0, 205), ("kabel", 100, 40)]

def kilau(x, y, ukuran):
    # bintang kecil berkilau
    pygame.draw.line(scene, (255, 255, 255), (x - ukuran, y), (x + ukuran, y), 2)
    pygame.draw.line(scene, (255, 255, 255), (x, y - ukuran), (x, y + ukuran), 2)

jeda_lempar = 450                        # jarak waktu antar lemparan sampah di cerita (ms)

def gelap(warna, f=0.58):
    # warna yang sama tapi lebih gelap (untuk garis tepi berwarna, bukan hitam)
    return tuple(int(v * f) for v in warna[:3])

def terang(warna, f=1.2, tambah=18):
    return tuple(min(255, int(v * f + tambah)) for v in warna[:3])

satuan_orang = 1.6                       # 1 satuan gambar orang = 1,6 piksel di layar
tangan_diam = (9, -33)                   # posisi tangan saat lengan turun (satuan, dari kaki)
tangan_lempar = (35, -67)                # posisi tangan saat melempar
cadangan_orang = {}                      # badan orang dilukis sekali saja lalu disimpan

def gambar_orang_tangan(x, y, hadap, ayun):
    # posisi tangan orang di layar (x, y = kaki), ayun 0 = lengan turun, 1 = lengan terayun
    tx = tangan_diam[0] + (tangan_lempar[0] - tangan_diam[0]) * ayun
    ty = tangan_diam[1] + (tangan_lempar[1] - tangan_diam[1]) * ayun
    return x + hadap * tx * satuan_orang, y + ty * satuan_orang

def lukis_badan_orang(warna_baju, gaya):
    # badan orang menghadap kanan: kepala, baju, celana, sepatu, kantong sampah (tanpa lengan depan)
    # dilukis 3x lebih besar lalu diperkecil supaya halus; tiap bagian: garis tepi berwarna + bayangan + kilap
    ss = 3
    k = satuan_orang * ss
    lebar, tinggi = int(110 * k), int(100 * k)
    ox, oy = 55 * k, 88 * k
    kanvas = pygame.Surface((lebar, tinggi), pygame.SRCALPHA)
    kulit, kulit_gelap = (247, 210, 172), (215, 160, 125)
    jeans, rambut = (52, 82, 148), (58, 40, 32)
    def P(px, py):
        return (int(ox + px * k), int(oy + py * k))
    def R(v):
        return max(1, int(v * k))
    def kaps(a, b, w):
        def gambar(s, c, t):
            pygame.draw.line(s, c, P(*a), P(*b), R(w + 2 * t))
            for titik in (a, b):
                pygame.draw.circle(s, c, P(*titik), R((w + 2 * t) / 2))
        return gambar
    def elips(cx, cy, rx, ry):
        def gambar(s, c, t):
            pygame.draw.ellipse(s, c, (ox + (cx - rx - t) * k, oy + (cy - ry - t) * k, 2 * (rx + t) * k, 2 * (ry + t) * k))
        return gambar
    def kotak(cx, cy, w, h, rad):
        def gambar(s, c, t):
            pygame.draw.rect(s, c, (ox + (cx - w / 2 - t) * k, oy + (cy - h / 2 - t) * k, (w + 2 * t) * k, (h + 2 * t) * k),
                             border_radius=R(rad))
        return gambar
    def poli(titik):
        def gambar(s, c, t):
            pygame.draw.polygon(s, c, [P(*p) for p in titik])
            if t > 0:
                pygame.draw.polygon(s, c, [P(*p) for p in titik], R(2 * t))
        return gambar
    def lukis(bentuk, warna, garis=0.5, acuan=False):
        # gambar bagian dengan garis tepi berwarna; kalau acuan=True kembalikan bentuknya (untuk bayangan)
        if garis:
            bentuk(kanvas, gelap(warna), garis)
        bentuk(kanvas, warna, 0)
        if acuan:
            ref = pygame.Surface((lebar, tinggi), pygame.SRCALPHA)
            bentuk(ref, (255, 255, 255), 0)
            return ref
    def bubuhi(ref, bentuk, warna):
        # warnai hanya bagian yang berada di dalam bentuk acuan (bayangan atau kilap)
        lap = pygame.Surface((lebar, tinggi), pygame.SRCALPHA)
        bentuk(lap, (255, 255, 255), 0)
        irisan = pygame.mask.from_surface(ref, 20).overlap_mask(pygame.mask.from_surface(lap, 20), (0, 0))
        kanvas.blit(irisan.to_surface(setcolor=warna, unsetcolor=(0, 0, 0, 0)), (0, 0))

    # bayangan di tanah
    pygame.draw.ellipse(kanvas, (0, 0, 20, 55), (ox - 25 * k, oy - 3.5 * k, 50 * k, 9 * k))
    pygame.draw.ellipse(kanvas, (0, 0, 20, 45), (ox - 17 * k, oy - 2 * k, 34 * k, 6 * k))

    # tangan belakang memegang kantong sampah
    lukis(kaps((-8, -50), (-13, -40), 6.6), warna_baju)
    lukis(kaps((-13, -40), (-15.5, -31), 4.6), kulit)
    # kantong: bentuk bergelombang + kilap + ikatan + botol menyembul
    titik_kantong = []
    for i in range(28):
        a = i / 28 * 2 * math.pi
        titik_kantong.append((-17 + (11 + 1.3 * math.sin(3 * a + 1)) * math.cos(a), -19 + (10.5 + 1.2 * math.sin(4 * a)) * math.sin(a)))
    kantong = poli(titik_kantong)
    ref_kantong = lukis(kantong, (44, 44, 56), 0.5, True)
    bubuhi(ref_kantong, elips(-21.5, -23.5, 4.2, 6), (120, 120, 150, 120))
    bubuhi(ref_kantong, elips(-12, -14, 6, 9), (0, 0, 15, 70))
    for a, b in (((-20, -28), (-22, -17)), ((-15, -26), (-13, -12))):
        pygame.draw.line(kanvas, (26, 26, 34), P(*a), P(*b), R(0.7))
    lukis(kaps((-13.5, -29), (-10.5, -36.5), 3.2), (185, 218, 242))                 # leher botol
    lukis(elips(-10, -37.6, 1.8, 1.4), (230, 60, 60), 0.35)                          # tutup botol
    lukis(poli([(-17, -29.5), (-22, -37), (-18.5, -38), (-16, -33), (-14, -38.5), (-11.5, -37.5), (-14.5, -29.5)]),
          (44, 44, 56), 0.4)                                                          # ikatan kantong

    # kaki (celana jeans) + sepatu kets
    lukis(kaps((-3.5, -27), (-6.5, -6), 7.4), gelap(jeans, 0.82))
    lukis(elips(-5.5, -2.2, 7.5, 3.2), (150, 150, 165), 0.4)
    lukis(elips(-5.5, -3.8, 7, 3.2), (238, 238, 245), 0.4)
    ref_kaki = lukis(kaps((3.5, -27), (6, -6), 7.4), jeans, 0.5, True)
    bubuhi(ref_kaki, elips(4.2, -18, 1.1, 9), (150, 185, 235, 90))                   # kilap celana
    lukis(elips(7.5, -2.2, 7.5, 3.2), (150, 150, 165), 0.4)
    lukis(elips(7.5, -3.8, 7, 3.2), (240, 240, 247), 0.4)
    pygame.draw.line(kanvas, (225, 70, 70), P(5, -3.8), P(11.5, -3.6), R(1.1))       # garis merah sepatu

    # badan (kaos) + bayangan sisi belakang + kilap + leher kaos
    badan = kotak(0, -39.5, 22, 28, 6)
    ref_badan = lukis(badan, warna_baju, 0.5, True)
    bubuhi(ref_badan, kotak(-7.5, -39.5, 8, 30, 3), tuple(gelap(warna_baju, 0.72)) + (150,))
    bubuhi(ref_badan, kotak(6.2, -41, 3.2, 20, 1.6), terang(warna_baju, 1.2, 30) + (170,))
    bubuhi(ref_badan, kotak(0, -26, 24, 5, 2), (0, 0, 20, 60))                        # ujung kaos lebih gelap
    pygame.draw.line(kanvas, gelap(warna_baju, 0.7), P(-9.5, -29), P(9.5, -29), R(0.8))
    # leher
    lukis(kotak(0, -56.5, 6, 6, 1), kulit, 0.4)
    pygame.draw.rect(kanvas, kulit_gelap, (*P(-3, -57.5), R(6), R(2.4)))
    lukis(elips(0, -54.6, 5.6, 2.7), kulit, 0.45)                                     # leher kaos bulat
    pygame.draw.arc(kanvas, terang(warna_baju, 1.05, 30), (ox - 6.2 * k, oy - 57.8 * k, 12.4 * k, 6.4 * k),
                    math.pi, 2 * math.pi, R(0.9))

    # rambut belakang (memberi volume) atau tidak kalau pakai topi
    if gaya == 0:
        lukis(elips(-1.2, -69, 11.2, 11), rambut, 0.4)
    # kepala
    kepala = elips(0, -67, 10.2, 10.8)
    ref_kepala = lukis(kepala, kulit, 0.5, True)
    bubuhi(ref_kepala, lambda s, c, t: (s.fill((255, 255, 255, 255)),
           pygame.draw.ellipse(s, (0, 0, 0, 0), (ox - 7 * k, oy - 76 * k, 20 * k, 20.5 * k))), kulit_gelap + (150,))
    lukis(elips(-8.3, -66.5, 2.5, 3.1), kulit, 0.4)                                  # telinga
    pygame.draw.ellipse(kanvas, kulit_gelap, (ox - 9.2 * k, oy - 68.2 * k, 1.9 * k, 3.4 * k))
    # rambut depan atau topi
    if gaya == 0:
        lukis(poli([(-10, -71), (-6.5, -77.5), (1, -79.5), (8, -76.5), (10.6, -70.5), (8.2, -71), (5.5, -73.6), (1.5, -72.6),
                    (-3, -72.2), (-6, -70)]), rambut, 0.4)
        pygame.draw.line(kanvas, terang(rambut, 1.7, 15), P(-4, -77), P(3, -78), R(0.9))
    else:
        kubah = pygame.Surface((lebar, tinggi), pygame.SRCALPHA)
        elips(0, -73, 10.8, 8)(kubah, (245, 200, 50), 0)
        kubah.fill((0, 0, 0, 0), (0, int(oy - 71.3 * k), lebar, tinggi))
        garis_kubah = pygame.Surface((lebar, tinggi), pygame.SRCALPHA)
        elips(0, -73, 10.8, 8)(garis_kubah, gelap((245, 200, 50)), 0.5)
        garis_kubah.fill((0, 0, 0, 0), (0, int(oy - 71.3 * k), lebar, tinggi))
        kanvas.blit(garis_kubah, (0, 0))
        elips_kubah = pygame.Surface((lebar, tinggi), pygame.SRCALPHA)
        elips(0, -73, 10.8, 8)(elips_kubah, (245, 200, 50), 0)
        elips_kubah.fill((0, 0, 0, 0), (0, int(oy - 71.3 * k), lebar, tinggi))
        kanvas.blit(elips_kubah, (0, 0))
        lukis(elips(8.5, -71.2, 7.5, 1.7), (225, 170, 30), 0.4)                      # lidah topi
        pygame.draw.line(kanvas, (255, 232, 140), P(-4, -77.5), P(2, -79), R(0.9))
        lukis(elips(-9.8, -68.5, 2.6, 3.4), rambut, 0.3)                              # rambut belakang di bawah topi
    # wajah: alis, mata, hidung, mulut, pipi
    for dx, miring in ((4.6, 0.5), (9.6, -0.5)):
        pygame.draw.line(kanvas, gelap(rambut, 0.8), P(dx - 2.5, -70.4 - miring), P(dx + 2.3, -70.4 + miring), R(1.0))
        pygame.draw.ellipse(kanvas, (255, 255, 255), (ox + (dx - 2.0) * k, oy - 69.2 * k, 4.0 * k, 4.8 * k))
        pygame.draw.circle(kanvas, (80, 52, 34), P(dx + 0.5, -66.9), R(1.55))
        pygame.draw.circle(kanvas, (15, 10, 10), P(dx + 0.6, -66.9), R(0.85))
        pygame.draw.circle(kanvas, (255, 255, 255), P(dx + 1.1, -67.6), R(0.45))
    lukis(elips(11, -64.4, 1.7, 1.5), kulit, 0.35)                                    # hidung
    pygame.draw.line(kanvas, (150, 66, 66), P(4.2, -60.4), P(6.6, -59.5), R(0.9))      # senyum miring
    pygame.draw.line(kanvas, (150, 66, 66), P(6.6, -59.5), P(8.8, -60.6), R(0.9))
    pipi = pygame.Surface((lebar, tinggi), pygame.SRCALPHA)
    pygame.draw.circle(pipi, (255, 120, 120, 95), P(6.8, -62.2), R(2.3))
    kanvas.blit(pipi, (0, 0))
    return pygame.transform.smoothscale(kanvas, (lebar // ss, tinggi // ss))

def lukis_lengan_orang(warna_baju, ayun):
    # lengan depan: bahu -> siku -> tangan (siku ditekuk), menghadap kanan; dikembalikan kecil + posisi pojok kiri atas
    ss = 3
    k = satuan_orang * ss
    x0, y0, lebar_u, tinggi_u = -8, -84, 56, 62                  # area gambar (satuan)
    kanvas = pygame.Surface((int(lebar_u * k), int(tinggi_u * k)), pygame.SRCALPHA)
    kulit = (247, 210, 172)
    def P(px, py):
        return (int((px - x0) * k), int((py - y0) * k))
    bahu = (6, -50)
    tx = tangan_diam[0] + (tangan_lempar[0] - tangan_diam[0]) * ayun
    ty = tangan_diam[1] + (tangan_lempar[1] - tangan_diam[1]) * ayun
    panjang = 17.5                                               # panjang lengan atas dan lengan bawah
    jarak = math.hypot(tx - bahu[0], ty - bahu[1])
    jarak = max(jarak, 0.01)
    h = math.sqrt(max(0.0, panjang ** 2 - (min(jarak, 2 * panjang) / 2) ** 2))
    tengah = ((bahu[0] + tx) / 2, (bahu[1] + ty) / 2)
    ux, uy = (tx - bahu[0]) / jarak, (ty - bahu[1]) / jarak
    kandidat = [(tengah[0] - uy * h, tengah[1] + ux * h), (tengah[0] + uy * h, tengah[1] - ux * h)]
    siku = max(kandidat, key=lambda p: p[1] - 0.3 * p[0])         # siku menekuk ke bawah-belakang
    def kaps(a, b, w, c):
        for lebar_garis, warna in ((w + 1.0, gelap(c)), (w, c)):
            pygame.draw.line(kanvas, warna, P(*a), P(*b), max(1, int(lebar_garis * k)))
            for titik in (a, b):
                pygame.draw.circle(kanvas, warna, P(*titik), max(1, int(lebar_garis * k / 2)))
    kaps(siku, (tx, ty), 4.6, kulit)                              # lengan bawah
    kaps(bahu, siku, 7.0, warna_baju)                             # lengan atas (lengan kaos)
    pygame.draw.circle(kanvas, gelap(kulit), P(tx + 0.8, ty - 0.4), int(3.9 * k))   # tangan
    pygame.draw.circle(kanvas, kulit, P(tx + 0.8, ty - 0.4), int(3.3 * k))
    pygame.draw.circle(kanvas, gelap(warna_baju, 0.72), P(*bahu), int(3.1 * k))     # bahu
    pygame.draw.circle(kanvas, warna_baju, P(*bahu), int(2.8 * k))
    kecil = pygame.transform.smoothscale(kanvas, (kanvas.get_width() // ss, kanvas.get_height() // ss))
    return kecil, (x0 * satuan_orang, y0 * satuan_orang)

def gambar_orang(x, y, hadap, ayun, warna_baju, gaya=0):
    # orang di tepi sungai yang membuang sampah (hadap 1 = ke kanan, -1 = ke kiri); tinggi sekitar 100 piksel
    kunci = (warna_baju, gaya)
    if kunci not in cadangan_orang:
        cadangan_orang[kunci] = lukis_badan_orang(warna_baju, gaya)
    badan = cadangan_orang[kunci]
    lengan, (lx, ly) = lukis_lengan_orang(warna_baju, round(ayun, 2))
    if hadap < 0:
        badan = pygame.transform.flip(badan, True, False)
        lengan = pygame.transform.flip(lengan, True, False)
        lx = -(lx + lengan.get_width())
    scene.blit(badan, (x - 55 * satuan_orang, y - 88 * satuan_orang))
    scene.blit(lengan, (x + lx, y + ly))
    return gambar_orang_tangan(x, y, hadap, ayun)

def gambar_adegan(nomor, t):
    # gambar kecil di atas teks, berbeda untuk tiap halaman cerita (t = lama halaman tampil)
    pusat = lebar_scene // 2
    if nomor == 0:                       # sungai jernih, ikan berenang
        for i, (dx, y) in enumerate(((-70, 120), (50, 170), (-10, 80))):
            scene.blit(gambar_cerita["ikan"], (pusat + dx + math.sin(t / 900 + i * 2) * 14,
                                               y + math.sin(t / 500 + i * 1.7) * 8))
        for i in range(7):
            if (t // 300 + i) % 3 == 0:
                kilau(lebar_tepi + 25 + (i * 53) % (lebar_sungai - 50), 55 + (i * 37) % 180, 5)
    elif nomor == 1:                     # orang di tepi sungai melempar sampah satu per satu
        daftar = sampah_cerita[:6]
        # lengan dua orang: kiri melempar sampah nomor genap, kanan nomor ganjil
        ayun = [0, 0]
        for i in range(len(daftar)):
            lokal = t - i * jeda_lempar
            if 0 <= lokal < 300:
                ayun[i % 2] = lokal / 300                      # lengan diayun ke depan
            elif 300 <= lokal < 600:
                ayun[i % 2] = 1 - (lokal - 300) / 300          # lengan turun lagi
        tangan = [gambar_orang(115, 175, 1, ayun[0], (210, 60, 60), 0),
                  gambar_orang(597, 250, -1, ayun[1], (50, 130, 210), 1)]
        for i, (jenis, dx, y) in enumerate(daftar):
            lokal = t - i * jeda_lempar
            if lokal < 0:
                continue
            akhir_x = pusat + dx - 28
            akhir_y = y + math.sin(t / 400 + i) * 4
            sisi = i % 2
            awal_x, awal_y = gambar_orang_tangan(115 if sisi == 0 else 597, 175 if sisi == 0 else 250,
                                                 1 if sisi == 0 else -1, 1)
            if lokal < 300:                              # masih dipegang orang
                kecil, cx, cy = 28, tangan[sisi][0], tangan[sisi][1]
            elif lokal < 900:                            # melayang melengkung ke sungai
                u = (lokal - 300) / 600
                kecil = int(28 + 28 * u)
                cx = awal_x + (akhir_x + 28 - awal_x) * u
                cy = awal_y + (akhir_y + 28 - awal_y) * u - 60 * math.sin(math.pi * u)
            else:                                        # mengapung di air
                kecil, cx, cy = 56, akhir_x + 28, akhir_y + 28
            kx, ky = cx - kecil / 2, cy - kecil / 2
            scene.blit(pygame.transform.scale(gambar_cerita[jenis], (kecil, kecil)), (kx, ky))
    elif nomor == 2:                     # air keruh, ikan pucat dan sulit bernapas
        for i, (jenis, dx, y) in enumerate(sampah_cerita):
            scene.blit(gambar_cerita[jenis], (pusat + dx - 28, y + math.sin(t / 400 + i) * 4))
        ikan_x = pusat - 40 + math.sin(t / 700) * 6
        ikan_y = 140 + math.sin(t / 450) * 4          # ikan di tengah, sampah di kiri dan kanan
        scene.blit(gambar_cerita["ikan_pucat"], (ikan_x, ikan_y))
        for i in range(3):               # gelembung naik dari ikan
            naik = (t / 18 + i * 20) % 60
            pygame.draw.circle(scene, (235, 245, 255), (int(ikan_x + 10 + i * 9), int(ikan_y - naik)), 3 + i, 1)
    else:                                # pahlawan datang, air makin jernih, ikan kembali
        p = min(1, t / 1500)
        y_perahu = 330 - 200 * (1 - (1 - p) ** 3)
        if p >= 1:                       # lingkaran cahaya berdenyut di sekitar perahu
            denyut = int(math.sin(t / 250) * 4)
            pygame.draw.circle(scene, (255, 235, 140), (pusat, int(y_perahu) + 51), 62 + denyut, 3)
            for i in range(5):
                if (t // 250 + i) % 3 == 0:
                    kilau(pusat - 80 + i * 40, int(y_perahu) - 10 + (i % 2) * 90, 6)
        scene.blit(gambar_cerita["perahu"], (pusat - 42, int(y_perahu) + math.sin(t / 300) * 2))
        if t > 1800:
            scene.blit(gambar_cerita["ikan"], (pusat - 120 + math.sin(t / 600) * 10, 100))
            scene.blit(gambar_cerita["ikan"], (pusat + 50 + math.sin(t / 700 + 2) * 10, 190))

def layar_cerita():
    global keruh
    sekarang = pygame.time.get_ticks()
    t = sekarang - cerita_mulai
    # kekeruhan air tiap halaman: jernih, mulai keruh, sangat keruh, lalu jernih lagi
    if cerita_nomor == 0:
        keruh = 0
    elif cerita_nomor == 1:
        keruh = min(45, t / 30)
    elif cerita_nomor == 2:
        keruh = 45 + min(50, t / 40)
    else:
        keruh = max(0, 95 - t / 25)
    gambar_sungai()
    gambar_air_keruh()
    gambar_adegan(cerita_nomor, t)
    # kotak tulisan dengan huruf yang muncul pelan-pelan
    teks = cerita_teks[cerita_nomor]
    jumlah = len(teks) if ketik_penuh else min(len(teks), t // kecepatan_ketik)
    kotak_transparan(56, 262, 600, 100, 190)
    pygame.draw.rect(scene, (120, 220, 255), (56, 262, 600, 100), 2, border_radius=12)
    sisa = jumlah
    y = 274
    for baris in bungkus_teks(teks, font_sedang, 568):
        if sisa <= 0:
            break
        tulis(baris[:sisa], font_sedang, warna_tulisan, 76, y)
        sisa -= len(baris) + 1
        y += 30
    # titik halaman di atas
    for i in range(len(cerita_teks)):
        warna_titik = (255, 215, 0) if i == cerita_nomor else (200, 200, 200)
        pygame.draw.circle(scene, warna_titik, (lebar_scene // 2 - 30 + i * 20, 16), 5 if i == cerita_nomor else 4)
    # petunjuk tombol
    if jumlah >= len(teks) and (sekarang // 500) % 2 == 0:
        kata = "SPASI = mulai" if cerita_nomor == len(cerita_teks) - 1 else "SPASI = lanjut"
        tulis(kata, font_kecil, warna_menang, lebar_scene - 70, 372, tengah=True)
    tulis("S = lewati cerita", font_kecil, (200, 200, 200), 90, 372, tengah=True)
    # halaman baru muncul pelan dari gelap
    if t < 400:
        gelap = pygame.Surface((lebar_scene, tinggi_scene))
        gelap.set_alpha(int(255 * (1 - t / 400)))
        scene.blit(gelap, (0, 0))

def cerita_lanjut():
    # SPASI: kalau tulisan belum selesai, tampilkan semua; kalau sudah, lanjut halaman berikutnya
    global cerita_nomor, cerita_aktif, cerita_mulai, ketik_penuh, keruh
    sekarang = pygame.time.get_ticks()
    teks = cerita_teks[cerita_nomor]
    if ketik_penuh == False and sekarang - cerita_mulai < len(teks) * kecepatan_ketik:
        ketik_penuh = True
    elif cerita_nomor >= len(cerita_teks) - 1:
        cerita_selesai()
    else:
        cerita_nomor += 1
        cerita_mulai = sekarang
        ketik_penuh = False

def cerita_selesai():
    # cerita habis atau dilewati: masuk ke layar judul
    global cerita_aktif, keruh
    cerita_aktif = False
    keruh = 0

##game loop
waktu_mulai = pygame.time.get_ticks()
cerita_mulai = waktu_mulai
while GAME_RUN:
    ## bagian event handler
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            GAME_RUN = False
        # ESC = keluar game, F = ganti layar penuh / jendela
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            GAME_RUN = False
        if event.type == pygame.KEYDOWN and event.key == pygame.K_f:
            try:
                pygame.display.toggle_fullscreen()
            except pygame.error:
                pass   # di sebagian komputer ganti mode tidak didukung, game tetap jalan
        # selama cerita: SPASI = lanjut, S = lewati (tombol lain tidak dipakai)
        if cerita_aktif:
            if event.type == pygame.KEYDOWN and event.key in (pygame.K_SPACE, pygame.K_RETURN):
                cerita_lanjut()
            if event.type == pygame.KEYDOWN and event.key == pygame.K_s:
                cerita_selesai()
            continue
        # 1 / 2 / 3 = pilih tingkat kesulitan (di layar judul atau layar akhir)
        if event.type == pygame.KEYDOWN and (GAME_MULAI == False or GAME_FINISH):
            if event.key in (pygame.K_1, pygame.K_2, pygame.K_3):
                tingkat_pilihan = event.key - pygame.K_1 + 1
                terapkan_tingkat()
        # T = tes suara: memainkan 5 efek suara satu per satu (di layar judul)
        if event.type == pygame.KEYDOWN and event.key == pygame.K_t and GAME_MULAI == False:
            for i, kunci in enumerate(nama_suara):
                pygame.time.set_timer(pygame.USEREVENT + 1 + i, 600 * (i + 1), loops=1)
        if pygame.USEREVENT + 1 <= event.type < pygame.USEREVENT + 1 + len(nama_suara):
            bunyi(list(nama_suara)[event.type - pygame.USEREVENT - 1])
        if event.type == pygame.KEYDOWN and event.key == pygame.K_h and GAME_MULAI == False:
            bantuan = not bantuan
        if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE and GAME_MULAI == False:
            bantuan = False
            mulai_permainan()
        if event.type == pygame.KEYDOWN and event.key == pygame.K_r and GAME_FINISH:
            mulai_permainan()

    sekarang = pygame.time.get_ticks()

    # sungai selalu mengalir, makin deras di level tinggi
    geser_latar = (geser_latar + 1 + bonus_arus) % tinggi_scene

    if cerita_aktif:
        layar_cerita()

    elif GAME_MULAI == False:
        layar_judul()

    elif GAME_FINISH == False:
        ##naik level: tiap 20 detik arus makin deras
        level_baru = 1 + (sekarang - waktu_mulai) // 1000 // naik_level_tiap
        level_baru = min(level_baru, level_maks)
        if level_baru > level:
            level = level_baru
            bonus_arus = level - 1
            pesan = "LEVEL " + str(level) + "!  Arus makin deras"
            pesan_sampai = sekarang + 1500
            # level terakhir: Gunung Sampah muncul
            if level == level_maks and bos_sudah == False:
                bos_sudah = True
                bos.muncul()
                pesan = "LEVEL " + str(level) + "!  Gunung Sampah datang!"
                pesan_sampai = sekarang + 2500

        ##combo putus kalau terlalu lama tidak ambil sampah
        if combo > 0 and sekarang > combo_sampai:
            combo = 0

        ##gerak (perahu tidak bisa bergerak saat macet)
        if sekarang >= macet_sampai:
            perahu.gerak()
        for benda in grup_sampah:
            benda.hanyut()
        for benda in grup_ikan:
            benda.hanyut()
        kayu.hanyut()
        if bos.aktif:
            bos.gerak(sekarang)

        ##power-up muncul berkala
        if powerup.aktif == False and sekarang >= powerup_berikut:
            powerup.muncul()
        if powerup.aktif:
            powerup.hanyut()

        ##magnet: sampah dekat perahu tertarik
        if sekarang < aktif_sampai["magnet"]:
            for benda in grup_sampah:
                dx = perahu.rect.centerx - benda.rect.centerx
                dy = perahu.rect.centery - benda.rect.centery
                jarak = math.hypot(dx, dy)
                if 0 < jarak < jarak_magnet:
                    benda.rect.x += round(tarikan_magnet * dx / jarak)
                    benda.rect.y += round(tarikan_magnet * dy / jarak)

        ##ambil sampah: poin sesuai jenisnya x pengali combo
        for benda in pygame.sprite.spritecollide(perahu, grup_sampah, False, kena_ambil):
            ambil_sampah(benda, sekarang)

        ##ambil power-up
        if powerup.aktif and pygame.sprite.collide_rect(perahu, powerup):
            aktif_sampai[powerup.jenis] = sekarang + jenis_powerup[powerup.jenis]["lama"]
            pesan = jenis_powerup[powerup.jenis]["nama"] + " aktif!"
            pesan_sampai = sekarang + 1000
            percikan(powerup.rect.centerx, powerup.rect.centery, jenis_powerup[powerup.jenis]["warna"])
            bunyi("powerup")
            powerup.aktif = False
            powerup_berikut = sekarang + random.randint(jeda_powerup_min, jeda_powerup_maks)

        ##tabrak ikan: -1 poin, -1 nyawa, combo putus (perisai melindungi)
        for benda in pygame.sprite.spritecollide(perahu, grup_ikan, False):
            if sekarang < aktif_sampai["perisai"] or sekarang < kebal_sampai:
                tambah_teks("Aman!", benda.rect.centerx, benda.rect.y, (170, 210, 255))
            else:
                skor = max(0, skor - 1)
                combo = 0
                tambah_teks("-1", benda.rect.centerx, benda.rect.y, warna_kalah)
                kurangi_nyawa(1, sekarang)
            benda.mulai_lagi()

        ##tabrak kayu: perahu macet (perisai melindungi)
        if pygame.sprite.collide_rect(perahu, kayu):
            if sekarang < aktif_sampai["perisai"]:
                tambah_teks("Aman!", kayu.rect.centerx, kayu.rect.y, (170, 210, 255))
            else:
                macet_sampai = sekarang + lama_macet
                combo = 0
                pesan = "MACET!  Kena kayu"
                pesan_sampai = sekarang + lama_macet
                kedip_sampai = sekarang + 200
                goyang_sampai = sekarang + 400
                bunyi("kena")
            kayu.mulai_lagi()
            kayu.rect.y -= jeda_kayu

        ##kayu lewat tidak apa-apa
        if kayu.rect.top > tinggi_scene:
            kayu.mulai_lagi()
            kayu.rect.y -= jeda_kayu

        ##Gunung Sampah: tabrak berkali-kali sampai hancur
        if bos.aktif:
            if bos.rect.colliderect(perahu.rect) and sekarang >= bos_pukul_sampai:
                bos.hp -= 1
                bos_pukul_sampai = sekarang + bos_jeda_pukul
                bos.rect.y -= 14                      # terdorong ke atas sedikit
                skor += bos_poin_pukul
                tambah_teks("+" + str(bos_poin_pukul), bos.rect.centerx, bos.rect.centery, warna_menang)
                percikan(bos.rect.centerx, bos.rect.bottom - 10, (200, 180, 140))
                goyang_sampai = sekarang + 120
                bunyi("bos")
                if bos.hp <= 0:
                    bos.aktif = False
                    skor += bos_poin
                    keruh = max(0, keruh - 25)
                    pesan = "GUNUNG SAMPAH HANCUR!  +" + str(bos_poin)
                    pesan_sampai = sekarang + 2000
                    for i in range(4):
                        percikan(bos.rect.centerx, bos.rect.centery, (255, 215, 0))
                    bunyi("legendary")
            elif bos.rect.top > tinggi_scene:
                bos.aktif = False
                kurangi_nyawa(bos_nyawa_lolos, sekarang)
                keruh = min(100, keruh + 25)
                pesan = "Gunung Sampah lolos!  Nyawa -" + str(bos_nyawa_lolos)
                pesan_sampai = sekarang + 2000

        ##power-up lewat tanpa diambil
        if powerup.aktif and powerup.rect.top > tinggi_scene:
            powerup.aktif = False
            powerup_berikut = sekarang + random.randint(jeda_powerup_min, jeda_powerup_maks)

        ##sampah lolos ke hilir: air makin keruh, sampah berat mengurangi nyawa
        for benda in grup_sampah:
            if benda.rect.top > tinggi_scene:
                data = jenis_sampah[benda.jenis]
                keruh = min(100, keruh + data["keruh_lolos"])
                if data["nyawa_lolos"] > 0:
                    kurangi_nyawa(data["nyawa_lolos"], sekarang)
                    tambah_teks("Nyawa -" + str(data["nyawa_lolos"]), benda.rect.centerx, tinggi_scene - 40, warna_kalah)
                benda.mulai_lagi()

        ##ikan lewat dengan selamat
        for benda in grup_ikan:
            if benda.rect.top > tinggi_scene:
                benda.mulai_lagi()

        ##cek kalah: nyawa habis
        if nyawa <= 0:
            nyawa = 0
            selesai("SUNGAI TERCEMAR!")

        ##cek waktu: setelah 1 menit, poin mencapai target = menang
        sisa_waktu = waktu_main - (sekarang - waktu_mulai) // 1000
        if sisa_waktu <= 0 and GAME_FINISH == False:
            sisa_waktu = 0
            if skor >= target_skor:
                selesai("SUNGAI BERSIH!")
            else:
                selesai("WAKTU HABIS!")

        ##tampil
        gambar_sungai()
        gambar_air_keruh()
        for benda in grup_sampah:
            benda.tampil()
        if powerup.aktif:
            powerup.tampil()
        for benda in grup_ikan:
            benda.tampil()
        kayu.tampil()
        if bos.aktif:
            bos.tampil()
        perahu.tampil()
        gambar_efek_powerup(sekarang)
        gambar_efek()
        gambar_panel()
        gambar_powerup_aktif(sekarang)

        ##pesan sementara di tengah layar
        if sekarang < pesan_sampai:
            lebar_pesan = font_sedang.size(pesan)[0] + 30
            pesan_y = 124 if sekarang < legendary_sampai else 64      # turun sedikit kalau banner LEGENDARY sedang tampil
            kotak_transparan(lebar_scene // 2 - lebar_pesan // 2, pesan_y, lebar_pesan, 32)
            tulis(pesan, font_sedang, warna_menang, lebar_scene / 2, pesan_y + 7, tengah=True)

        ##banner LEGENDARY saat dapat kabel
        if sekarang < legendary_sampai:
            gambar_legendary(sekarang)

        ##kilau emas saat LEGENDARY
        if sekarang < emas_sampai:
            emas = pygame.Surface((lebar_scene, tinggi_scene), pygame.SRCALPHA)
            emas.fill((255, 215, 0, 45))
            scene.blit(emas, (0, 0))

        ##kedip merah saat tabrakan
        if sekarang < kedip_sampai:
            merah = pygame.Surface((lebar_scene, tinggi_scene), pygame.SRCALPHA)
            merah.fill((255, 0, 0, 70))
            scene.blit(merah, (0, 0))

        ##peringatan: tinggal 1 hati, pinggir layar berdenyut merah
        if nyawa == 1:
            denyut = pygame.Surface((lebar_scene, tinggi_scene), pygame.SRCALPHA)
            pygame.draw.rect(denyut, (255, 0, 0, int(80 + 50 * math.sin(sekarang / 150))), (0, 0, lebar_scene, tinggi_scene), 8)
            scene.blit(denyut, (0, 0))

        ##layar bergetar saat tabrakan
        if sekarang < goyang_sampai:
            salinan = scene.copy()
            scene.fill((0, 0, 0))
            scene.blit(salinan, (random.randint(-5, 5), random.randint(-5, 5)))

    else:
        ##layar akhir
        gambar_sungai()
        gambar_air_keruh()
        kotak_transparan(lebar_scene // 2 - 210, 20, 420, 360, 190)
        if hasil == "SUNGAI BERSIH!":
            tulis(hasil, font_besar, warna_menang, lebar_scene / 2, 36, tengah=True)
        else:
            tulis(hasil, font_besar, warna_kalah, lebar_scene / 2, 36, tengah=True)
        # bintang sesuai persen poin terhadap target (apa pun hasil akhirnya)
        persen = skor / target_skor
        bintang = 0
        if persen >= 1:
            bintang = 3
        elif persen >= bintang_2:
            bintang = 2
        elif persen >= bintang_1:
            bintang = 1
        for i in range(3):
            gambar_bintang(lebar_scene / 2 - 60 + i * 60, 100, 24, i < bintang)
        tulis("Poin: " + str(skor) + " / target " + str(target_skor), font_sedang, warna_tulisan, lebar_scene / 2, 138, tengah=True)
        # sisa nyawa
        for i in range(nyawa_awal):
            gambar_hati(lebar_scene / 2 - (nyawa_awal - 1) * 11 + i * 22, 180, 17, i < nyawa)
        tulis("Combo terbaik: " + str(combo_terbaik), font_kecil, warna_tulisan, lebar_scene / 2, 200, tengah=True)
        if jumlah_kabel > 0:
            tulis("LEGENDARY didapat: " + str(jumlah_kabel) + "x", font_kecil, (255, 200, 40), lebar_scene / 2, 220, tengah=True)
        # fakta lingkungan
        tulis("Tahukah kamu?", font_kecil, warna_hijau, lebar_scene / 2, 252, tengah=True)
        y_fakta = 272
        for baris in bungkus_teks(fakta_akhir, font_kecil, 370):
            tulis(baris, font_kecil, warna_tulisan, lebar_scene / 2, y_fakta, tengah=True)
            y_fakta += 19
        tulis("Tingkat: " + tingkat[tingkat_pilihan]["nama"] + "  (tekan 1 / 2 / 3 untuk ganti)", font_kecil, (200, 200, 200),
              lebar_scene / 2, 336, tengah=True)
        if (sekarang // 500) % 2 == 0:
            tulis("Tekan R untuk main lagi", font_kecil, warna_menang, lebar_scene / 2, 357, tengah=True)

    ##bagian penting
    fps.tick(60)
    pygame.display.update()