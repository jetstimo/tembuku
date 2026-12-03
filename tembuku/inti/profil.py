# -*- coding: utf-8 -*-
# Tembuku - parameter keputusan. Copyright (C) 2026 Joseph Edward Timothy Siahaan. GPL-3.0-or-later (lihat LICENSE).
"""Setiap angka membawa dasar & sumbernya. 'KEBIJAKAN' = kebijakan internal yang dapat diubah di bagian Advanced;
'DATA' = dikalibrasi dari desain feeder riil yang disetujui (Bitung & Tomohon, 4-5 Nov 2026); 'STANDAR' = rujukan."""
import copy

BAWAAN = {
    "radius_cari_m": (3000, "KEBIJAKAN", "Radius pencarian feeder di sekitar FDT; cabang terpanjang di data riil 1.466 m"),
    "tube_per_fdt": (1, "KEBIJAKAN+DATA", "1 FDT = 1 tube (12 core). Splitter FDT terbesar di data 12x1x4 = 12 core; "
                     "semua feeder di data <= 8 FDT per kabel 96C (8 tube)"),
    "mode_kapasitas": ("tube", "KEBIJAKAN", "'tube' = tube utuh per FDT; 'core' = 1 core per splitter 1:4 (praktik sebagian operator)"),
    "produk_feeder": ("", "KEBIJAKAN", "Jenis produk kabel INVENTARIS yang boleh dipakai core-nya (dipisah koma; kosong = tidak ada). Aturan "
                      "engineering 11-11-2026: compile desain feeder adalah satu-satunya sumber kapasitas tube; inventaris kabel hanya "
                      "referensi koridor tiang. Isi mis. 'FTTH' hanya bila inventaris memang mencatat sisa core yang terverifikasi"),
    "tube_kelompok_96": ("1-8", "KEBIJAKAN", "Nomor tube kabel induk 144F yang dicabangkan lewat kabel 96F (T1-T8). Nomor T pada folder "
                         "compile adalah nomor tube ini; FDT ke-1..8 sebuah feeder memakai tube ini lewat kabel 96F"),
    "tube_kelompok_48": ("9-12", "KEBIJAKAN", "Nomor tube kabel induk 144F yang dicabangkan lewat kabel 48F dari closure 144 di POP (T9-T12). "
                         "Satu FDT = satu tube; dipilih nomor terkecil yang masih kosong"),
    "batas_48f_km": (4.0, "KEBIJAKAN", "Arahan atasan 18-11-2026: jalur POP->FDT (jalur aktual) sampai batas ini memakai kabel "
                     "48 core (cabang 48F, T9-T12), lebih jauh memakai kabel 96 core (96F, T1-T8). Berlaku untuk kelompok "
                     "tube dan ukuran kabel baru ke FDT, juga kabel distribusi feeder baru. Dapat diubah (dulu 6 km)"),
    "tolak_jalur_memutar": (False, "KEBIJAKAN", "Arahan atasan 18-11-2026: bila ada feeder existing dengan tube kosong, FDT "
                            "baru masuk ke feeder itu. Bawaan Tidak: panjang jalur lewat feeder dibanding feeder baru "
                            "(rasio_jalur_maks) hanya dicatat, tidak menolak; kandidat yang jalurnya dalam batas tetap "
                            "didahulukan, yang memutar dipakai hanya sebagai ganti feeder baru. Ya = aturan versi 1.4.x "
                            "(ditolak bila lebih dari rasio_jalur_maks)"),
    "feeder_baru_ikut_jarak": (True, "KEBIJAKAN", "Arahan atasan 18-11-2026: kabel distribusi feeder baru (setelah closure "
                               "144) 48 core bila jalur POP->FDT sampai batas_48f_km, 96 core bila lebih. Tidak = selalu "
                               "core_feeder_baru"),
    "proyek_satu_feeder": (True, "KEBIJAKAN", "Arahan atasan 18-11-2026 (kasus Rajawali): FDT dalam satu berkas proyek "
                           "dirancang bersama. Feeder existing hanya dipakai bila tube kosongnya cukup untuk semua FDT "
                           "proyek itu, dan FDT berikutnya ikut feeder FDT pertama, jadi satu cluster tidak dipecah ke "
                           "feeder penuh dan feeder baru"),
    "proyek_jarak_maks_m": (2000, "KEBIJAKAN", "FDT dalam satu berkas yang berjauhan lebih dari ini dianggap proyek "
                            "terpisah"),
    "pola_slack_144": (True, "KEBIJAKAN", "Feeder baru: panjang kabel 144F mengikuti pola slack ujung per nomor feeder (F01 100-250 m, "
                       "F02 150-300 m, bergeser 50 m per feeder; dipakai titik tengah, paling panjang 750 m). Tidak = pakai stub_144_m"),
    "maks_144_m": (750, "KEBIJAKAN", "Panjang maksimum kabel 144F dari POP"),
    "closure_lubang_maks": (6, "KEBIJAKAN", "Jumlah lubang kabel satu closure: 1 masuk + paling banyak 5 keluar. Closure existing yang "
                            "sudah penuh tidak dipakai sebagai titik sambung"),
    "tulis_tiang": (False, "DATA", "Tulis titik tiang baru (7 m tiap tiang_m, 9 m di kedua sisi penyeberangan) ke folder Tiang di KMZ "
                    "desain. Bawaan Tidak: desainer tidak menaruh titik tiang (0 dari 46 traksi di 4 compile) dan menandai "
                    "ruas tiang baru dengan garis New Infra, jadi titik tiang bisa terhitung dua kali di aplikasi BOM. "
                    "Perkiraan tiang tetap ada di keterangan garis New Infra dan di KMZ analisis"),
    "tiang_m": (50, "KEBIJAKAN", "Jarak antar tiang baru di ruas New Infra"),
    "utamakan_aturan_6km": (False, "DATA", "PDF 3.1 + 3.2 (Ya = ikuti PDF apa adanya): kandidat dengan kelompok tube sesuai batas jarak "
                            "48/96 (batas_48f_km) "
                            "didahulukan. Bawaan Tidak: redaman ditentukan panjang jalur, bukan jumlah serat (ITU-T G.652/G.984.2), "
                            "dan uji 213 desain 4 kota: folder F/T sama 54 % bila Tidak vs 36 % bila Ya, kabel baru 421 vs 563 km. "
                            "Larangan cabang 48F lebih jauh dari batas_48f_km tetap berlaku"),
    "biaya_colo_cable": (1.0, "KEBIJAKAN", "Evaluasi atasan 16-11-2026: biaya relatif per meter menumpang kabel feeder yang ada "
                         "(colo cable) = 1"),
    "biaya_colo_pole": (20.0, "KEBIJAKAN", "Evaluasi atasan 16-11-2026: kabel baru di tiang yang sudah ada (colo pole) = 20 kali "
                        "colo cable per meter"),
    "biaya_new_infra": (100.0, "KEBIJAKAN", "Evaluasi atasan 16-11-2026: kabel baru dengan tiang baru (new infra) = 5 kali colo "
                        "pole = 100 kali colo cable per meter. Kandidat yang lolos diurutkan dari biaya termurah"),
    "kabel_dari_sisa_tube": (True, "KEBIJAKAN", "Arahan revisi 23-11-2026 (PRIORITAS): ukuran kabel baru dari feeder ke FDT "
                             "mengikuti jumlah tube yang dibawanya (kabel 48 core = 4 tube): sampai batas_tube_kabel_48 "
                             "tube -> kabel 48, lebih -> kabel 96; kabel FDT pertama sebuah proyek membawa tube seluruh "
                             "proyek. Sesudah itu baru aturan jarak (batas_48f_km) berlaku: memilih jalur tube 48F/96F dan "
                             "ukuran kabel feeder baru"),
    "batas_tube_kabel_48": (4, "KEBIJAKAN", "Jumlah tube paling banyak yang dibawa kabel 48 (lebih dari ini kabel 96)"),
    "gabung_proyek": (True, "KEBIJAKAN", "Masukan 23-11-2026: FDT satu proyek (satu berkas, berdekatan, feeder sama) "
                      "dijadikan SATU berkas hasil dengan satu folder traksi (mis. F1_T2-T3), seperti desain di compile; FDT "
                      "berikutnya menyambung ke kabel baru FDT pertama sehingga tidak ada dua kabel sejajar"),
    "tulis_route_existing": (True, "KEBIJAKAN", "Ya = folder 'Informasi Route Existing' (kabel inventaris yang dilalui, NAME "
                             "dan DESCR2) dibuat di KMZ dan layer QGIS. Tidak = bagian ini dilewati seluruhnya (lebih "
                             "cepat). Saat Run, Tembuku bertanya bila belum ada pilihan yang diingat"),
    "toleransi_48f_m": (200.0, "KEBIJAKAN", "Aturan 2 (30-11-2026): FDT sampai batas_48f_km memakai jalur 48F (T9-T12) "
                        "bila kabel barunya paling banyak sekian meter lebih panjang daripada pilihan terdekat di jalur "
                        "96F (T1-T8), supaya T1-T8 tersisa untuk FDT yang jauh; lebih dari itu dipakai pilihan terdekat. "
                        "0 = tidak mendahulukan 48F"),
    "closure_utama_m": (100.0, "KEBIJAKAN", "Arahan revisi 23-11-2026: menyambung boleh di slack, tetapi closure existing "
                        "diutamakan. Closure di kabel yang sama menggantikan slack bila kabel barunya paling banyak sekian "
                        "meter lebih panjang (atau lebih pendek). Diuji 14 wilayah: 600 m menukar slack tepat di FDT dengan "
                        "closure 400 m lebih jauh (Tomohon KEN01 1 -> 419 m), 100 m tidak"),
    "arah_utara_selatan": (True, "KEBIJAKAN", "Arahan finalisasi: FDT di utara POP hanya memakai feeder yang keluar ke arah "
                           "utara dari POP, FDT di selatan hanya feeder ke arah selatan (dan sebaliknya tidak boleh)"),
    "toleransi_utara_selatan_m": (150.0, "KEBIJAKAN", "FDT atau feeder yang beda utara-selatannya dari POP kurang dari ini "
                                  "dianggap sejajar POP (aturan utara/selatan tidak diterapkan)"),
    "tulis_hanger": (True, "KEBIJAKAN", "Ya = tulis titik hanger/slack baru (tiap hanger_m, di titik sambung dan di FDT), "
                     "seperti template APD dan versi 1.4.4"),
    "tulis_otb_eksisting": (True, "KEBIJAKAN", "Ya = tulis titik 'OTB Existing' dan OLT di POP saat menumpang feeder yang "
                            "ada, sebagai penanda ujung awal kabel (seperti versi 1.4.4)"),
    "tulis_kmz_analisis": (False, "KEBIJAKAN", "Ya = tulis juga KMZ pendamping berakhiran _ANALISIS (kandidat, titik sambung, "
                           "garis bantu). Bawaan Tidak: isinya sudah ada di laporan HTML dan layer QGIS"),
    "margin_wajib": (False, "KEBIJAKAN", "Ya = margin cadangan (margin_db) ikut menjadi syarat tolak. Bawaan Tidak: nilai "
                     "komponen sudah nilai MAKSIMUM standar (kasus terburuk), jadi kandidat hanya ditolak bila redaman tanpa "
                     "margin melewati batas kelas GPON; bila margin cadangan tidak cukup diberi tanda ukur di lapangan"),
    "toleransi_slack_antar_m": (6000, "KEBIJAKAN", "Evaluasi atasan 16-11-2026: slack/closure existing dari compile dipakai sebagai "
                                "titik sambung (titik branching). PDF 3.3: titik sambung di slack, closure atau ujung kabel existing didahulukan bila kabel "
                                "barunya paling banyak sekian meter (atau 15 %) lebih panjang. Closure di tengah kabel tetap bisa "
                                "dipasang (midspan access, panduan pabrikan), jadi menambah kabel berkilometer demi slack tidak "
                                "sepadan; titik sambung tengah kabel diberi tanda Perlu dicek. Uji 213 desain: 300 m 421 km / 99 "
                                "perlu dicek; 600 m 425 km / 92 (F/T sama tertinggi); 1000 m 434 km / 81; selalu 481 km / 60. "
                                "6000 = ikuti PDF apa adanya"),
    "slack_min_kabel_m": (0, "KEBIJAKAN", "Prioritas titik sambung di slack/closure/ujung kabel hanya berlaku bila kabel baru kandidat "
                          "terbaik paling sedikit sekian meter. FDT yang menempel di kabel feeder disambung di dekat FDT, "
                          "seperti desain nyata"),
    "kelas_jalan_hindari": ("pedestrian,footway,path,steps,cycleway,bridleway,motorway,motorway_link", "KEBIJAKAN",
                            "Kelas jalan OpenStreetMap yang tidak dipakai untuk jalur kabel baru (PDF: hindari footway dan "
                            "motorway, dapat diatur; dipisah koma)"),
    "kelas_seberang": ("trunk,trunk_link,primary,primary_link,secondary,secondary_link,tertiary,tertiary_link,residential,"
                       "unclassified", "KEBIJAKAN", "Kelas jalan yang dihitung sebagai penyeberangan (tiang 9 m di kedua sisi). "
                       "Jalan servis, gang (living_street) dan track tidak dihitung"),
    "koridor_min": (0.25, "KEBIJAKAN", "Cabang 48F baru dari closure 144 hanya dipakai bila paling sedikit sekian bagian jalurnya mengikuti "
                    "koridor kabel/tiang feeder itu sendiri (kesesuaian arah feeder terhadap cluster)"),
    "tap_slack_m": (10, "KEBIJAKAN", "Titik sambung dianggap berada di slack/closure existing bila jaraknya <= sekian meter (0-5 m kuat, "
                    "5-10 m perlu dicek, > 10 m bukan slack itu)"),
    "tap_slack_toleransi_m": (6000, "KEBIJAKAN", "Titik sambung dipindah ke slack/closure existing terdekat bila kabel barunya paling banyak "
                              "sekian meter lebih panjang daripada titik sambung bebas"),
    "hanger_m": (300, "KEBIJAKAN", "Jarak antar titik hanger/slack di sepanjang kabel baru, dihitung dari awal penarikan"),
    "detour_lurus_maks_m": (1000, "KEBIJAKAN", "Batas memutar (detour_maks) hanya diuji bila jarak lurus titik sambung ke FDT kurang dari ini; "
                            "cabang panjang mengikuti jalan dan wajar memutar lebih"),
    "core_feeder_min": (48, "KEBIJAKAN", "Kabel inventaris < 48 core dianggap kabel distribusi, bukan feeder"),
    "core_per_tube": (12, "STANDAR", "ANSI/TIA-598-D (2014) + Addendum 1 (2018): 12 warna serat per tube; notasi 24/2, "
                      "48/4, 96/8"),
    "cadangan_tube": (0, "KEBIJAKAN", "Tube yang disisakan di feeder setelah alokasi"),
    "pakai_spare_kosong": (True, "KEBIJAKAN", "Kabel inventaris tanpa data core cadangan (spare) tetap ditampilkan sebagai kandidat yang sisa tube-nya belum pasti (peringkat diturunkan), tidak pernah langsung dipakai"),
    "cos_arah_min": (0.5, "DATA", "Feeder dianggap searah bila melenceng paling banyak 60° dari arah POP ke FDT (nilai 0,5 = 60°). Desain nyata: 7 dari 10 melenceng kurang dari 23°"),
    "jarak_dekat_m": (300, "DATA", "Bila FDT sudah sangat dekat dengan kabel (<= 300 m), arah kabel tidak menentukan. Desain nyata: kabel yang melenceng 141° pun dipakai pada jarak 144 m"),
    "detour_maks": (1.5, "DATA", "Panjang kabel baru / jarak lurus tap-FDT untuk cabang pendek (< detour_lurus_maks_m); data riil 1,01-1,30"),
    "cabang_maks_m": (6000, "KEBIJAKAN", "Kabel baru titik sambung->FDT terpanjang yang masih masuk akal saat menumpang feeder yang ada "
                      "(cabang 48F baru dari closure 144 di POP bisa sepanjang jalur POP->FDT; desain nyata Bengkulu 3,7 km)"),
    "rasio_jalur_maks": (1.24, "DATA", "Searah ke FDT: panjang serat bila menumpang feeder yang ada (POP->titik sambung->FDT) <= 1,24 x feeder baru "
                         "langsung dari POP. Dikalibrasi pada 17 traksi riil Bitung & Tomohon (menumpang <= 1,23; feeder baru "
                         ">= 1,25); keputusan dalam +-0,05 dari ambang ditandai BATAS untuk ditinjau. Sejak 1.5.0 hanya "
                         "menolak bila tolak_jalur_memutar = Ya"),
    "zona_batas": (0.05, "KEBIJAKAN", "Hasil yang selisihnya kurang dari 0,05 dari batas panjang jalur ditandai 'perlu ditinjau'"),
    "faktor_tiang_eksisting": (0.2, "KEBIJAKAN", "Bobot jalur per meter menumpang tiang yang sudah ada dibanding jalan (tiang baru = 1): "
                               "colo pole 20 / new infra 100 = 0,2 (evaluasi atasan 16-11-2026)"),
    "faktor_akses": (1.2, "KEBIJAKAN", "Sambungan lurus FDT/POP ke jaringan terdekat (<= 150 m)"),
    "faktor_bebas": (4.0, "KEBIJAKAN", "Bobot biaya garis bantu lurus saat data jalan ADA: garis bantu hanya dipakai bila jalur jalan/tiang "
                     "lebih dari 4x lebih panjang (desain nyata mengikuti jalan 100 %). Tanpa data jalan dipakai 1,35"),
    "faktor_garis_bantu": (1.35, "DATA", "Panjang nyata jalur yang masih berupa garis bantu lurus = 1,35 x lurus "
                           "(7 feeder baru riil: jalur/lurus 1,06-1,65, rata-rata 1,35)"),
    "akses_maks_m": (150, "KEBIJAKAN", "Jarak maksimum FDT/POP ke jalan/kabel terdekat"),
    "sambung_kabel_m": (12, "DATA", "Dua kabel <= 12 m dianggap satu tiang/satu koridor. Dasar: GPS ponsel tipikal "
                        "akurat dalam radius 4,9 m di langit terbuka (GPS.gov, GPS Accuracy); dua titik survei -> ~10 m"),
    "sambung_jalan_m": (25, "KEBIJAKAN", "Kabel ke jalan: tiang di bahu jalan (<= 25 m dari as jalan)"),
    "rapat_m": (25, "KEBIJAKAN", "Kerapatan titik calon tap di sepanjang kabel"),
    "faktor_jalur_feeder": (1.5, "DATA", "Bila jalur kabel POP->tap tidak tersambung di data: panjang = 1,5 x lurus "
                            "(data riil: jalur sebenarnya 1,27-1,65 x garis lurus)"),
    "core_cabang": (48, "DATA", "Kabel cabang titik sambung->FDT: 48C (pola semua desain menumpang di data riil)"),
    "core_feeder_baru": (96, "DATA", "Feeder baru: OTB 144 + 144C ke Closure 144 (slack) lalu 96C (pola T1 di data riil)"),
    "stub_144_m": (75, "DATA", "Panjang 144C dari OTB ke Closure 144: data riil 40-93 m"),
    "closure_tap": (96, "KEBIJAKAN", "Evaluasi atasan 16-11-2026: setiap titik sambung baru di slack otomatis New Closure 96. "
                    "'auto' = sebesar kabel yang disambung (144/96/48; closure existing dipakai "
                    "bila titik sambungnya di closure existing), atau angka tetap mis. 96"),
    "slack_m": (10, "STANDAR", "ITU-T L.163 (11/2018): sisakan panjang kabel >= 10 m per ujung untuk penyambungan "
                "(L.163 juga menyarankan ~10 % lebih untuk kabel permukaan; panjang rute Tembuku sudah dikalibrasi)"),
    "pop_maks_m": (20000, "STANDAR", "POP dianggap melayani FDT hanya dalam 20 km: jangkauan fisik GPON 10 atau 20 km, "
                   "jangkauan logis 60 km (ITU-T G.984.1)"),
    "fiber_db_km": (0.40, "STANDAR", "Redaman kabel maksimum G.652.D 0,40 dB/km pada 1310-1625 nm (ITU-T G.652 08/2024, "
                    "tabel atribut kabel). 1310 nm = arah upstream GPON, kasus terburuk"),
    "splitter_fdt_db": (7.4, "STANDAR", "Splitter 1:4, insertion loss MAKSIMUM 7,4 dB (tipikal 6,8) termasuk sambungan "
                        "(ITU-T G.9940 12/2023 Tabel I.1; IEC 61753-031-2)"),
    "splitter_fat_db": (10.5, "STANDAR", "Splitter 1:8, insertion loss MAKSIMUM 10,5 dB (tipikal 10,2) termasuk sambungan "
                        "(ITU-T G.9940 12/2023 Tabel I.1; IEC 61753-031-2)"),
    "konektor_n": (4, "KEBIJAKAN", "Jumlah pasangan konektor di jalur: OLT, ODF, FDT, FAT"),
    "konektor_db": (0.5, "STANDAR", "Insertion loss MAKSIMUM konektor serat tunggal 0,5 dB (ITU-T G.671 11/2025 kl. 6.7)"),
    "splice_db": (0.15, "STANDAR", "Sambungan fusi 0,15 dB (nilai tipikal fusi passive-alignment, ITU-T G.671 catatan 9; "
                  "fusi active-alignment tipikal 0,08 dB)"),
    "margin_db": (3.0, "KEBIJAKAN", "Margin untuk perubahan kabel, sambungan tambahan, penuaan dan suhu. ITU-T G.652 "
                  "Lampiran I dan G-Sup.39 mewajibkan margin 'yang sesuai' tanpa angka tetap; 3 dB = kebijakan desain"),
    "kelas_olt_db": (28.0, "STANDAR", "GPON kelas B+: redaman ODN 13-28 dB (ITU-T G.984.2 08/2019, Annex A Tabel A.2). "
                     "Kelas C+ = 17-32 dB"),
    "distribusi_km": (1.0, "KEBIJAKAN", "Panjang distribusi FDT->pelanggan terjauh untuk link budget"),
}


# Kosakata keluaran (KMZ/laporan). Bawaan GENERIK - plugin tidak memuat nama merek/perusahaan. Organisasi dapat
# menimpanya dengan berkas JSON di luar plugin (lihat istilah()), mis. agar label sama persis dengan template internal.
ISTILAH_BAWAAN = {
    "label_tiang_nasional": "Colo Pole (jaringan eksisting)",
    "label_tiang_compile": "Colo Pole FTTH",
    "label_colo_compile": "Colo FTTH (on going)",
    "label_colo_ftth": "Colo FTTH",
    "label_colo_lain": "Colo Cable",
    # aturan label colo kabel nasional: [kolom, teks yang dicari (huruf besar), label] - dicek berurutan
    "aturan_label_colo": [],
    # petunjuk tambahan nama berkas inventaris kabel nasional (peran tetap dikenali dari atribut)
    "petunjuk_berkas_nasional": ["ALL CABLE", "CABLE INVENTORY", "INVENTARIS KABEL"],
    # nama atribut yang menandai titik POP/OLT di KMZ POP organisasi
    "atribut_pop": [],
}


def istilah(paths=()):
    """Gabungkan ISTILAH_BAWAAN dengan JSON organisasi (berkas pertama yang ada menang, kunci tak dikenal diabaikan)."""
    import json
    import os
    out = dict(ISTILAH_BAWAAN)
    for p in paths:
        if p and os.path.isfile(p):
            try:
                with open(p, encoding="utf-8") as fh:
                    d = json.load(fh)
            except (OSError, ValueError) as e:
                d = None
                out["_galat"] = "%s: %s" % (p, e)
            if not isinstance(d, dict):
                out.setdefault("_galat", "%s: isi harus berupa objek JSON {...}" % p)
                continue
            for k, v in d.items():
                if k in out and isinstance(v, type(out[k])):
                    out[k] = v
            out["_sumber"] = p
            break
    return out


def baru(ubah=None):
    p = {k: v[0] for k, v in BAWAAN.items()}
    for k, v in (ubah or {}).items():
        if k in p:
            try:
                p[k] = type(p[k])(v) if not isinstance(p[k], bool) else (
                    v if isinstance(v, bool) else str(v).strip().lower() in ("1", "true", "ya", "y", "yes", "on"))
            except (TypeError, ValueError):     # nilai tak terbaca: bawaan dipertahankan, tidak menghentikan analisis
                pass
    return p


def rentang_tube(teks, bawaan=()):
    """'1-8' / '9,10,11,12' / 'T9-T12' -> himpunan nomor tube (1..48). Teks tak terbaca -> bawaan."""
    from . import validasi
    out = validasi.nomor_tube(teks)
    return out or set(bawaan)


def dasar():
    return copy.deepcopy(BAWAAN)


# Plain-English name and explanation of every parameter, for the user interface (the report keeps the Indonesian basis).
# Label parameter dalam bahasa Indonesia untuk laporan (pengganti nama kunci internal)
LABEL_ID = {
    "radius_cari_m": "Radius pencarian feeder (m)", "tube_per_fdt": "Tube per FDT",
    "mode_kapasitas": "Cara hitung kapasitas", "produk_feeder": "Jenis produk kabel yang boleh dipakai",
    "core_feeder_min": "Ukuran feeder terkecil (core)", "core_per_tube": "Core per tube",
    "tube_kelompok_96": "Tube 144F untuk cabang 96F", "tube_kelompok_48": "Tube 144F untuk cabang 48F",
    "pola_slack_144": "Panjang 144F mengikuti pola slack per feeder", "maks_144_m": "Panjang maksimum kabel 144F (m)",
    "closure_lubang_maks": "Lubang kabel per closure", "tulis_tiang": "Tulis tiang baru di New Infra",
    "tiang_m": "Jarak antar tiang baru (m)",
    "batas_48f_km": "Batas jarak kabel 48 core (km; lebih jauh 96 core)",
    "utamakan_aturan_6km": "Dahulukan kelompok tube sesuai aturan jarak 48/96",
    "tolak_jalur_memutar": "Tolak feeder bila jalurnya jauh lebih panjang dari feeder baru",
    "feeder_baru_ikut_jarak": "Kabel feeder baru 48/96 core mengikuti jarak",
    "proyek_satu_feeder": "FDT satu proyek dirancang bersama", "proyek_jarak_maks_m": "Jarak maksimum FDT satu proyek (m)",
    "toleransi_slack_antar_m": "Toleransi mendahulukan titik sambung di slack/ujung kabel existing (m)",
    "slack_min_kabel_m": "Prioritas slack mulai dari panjang kabel baru (m)",
    "kelas_jalan_hindari": "Kelas jalan yang dihindari", "kelas_seberang": "Kelas jalan untuk tiang 9 m penyeberangan", "koridor_min": "Bagian jalur minimum di koridor feeder sendiri",
    "tap_slack_m": "Jarak titik sambung ke slack/closure existing (m)",
    "tap_slack_toleransi_m": "Toleransi memindah titik sambung ke slack existing (m)", "hanger_m": "Jarak antar hanger (m)",
    "detour_lurus_maks_m": "Batas memutar hanya untuk cabang lebih pendek dari (m)",
    "cadangan_tube": "Tube cadangan yang disisakan", "pakai_spare_kosong": "Tampilkan kabel tanpa data cadangan",
    "cos_arah_min": "Arah feeder minimum (0,5 = boleh melenceng 60°)", "jarak_dekat_m": "Jarak 'sangat dekat' ke kabel (m)",
    "detour_maks": "Batas memutar kabel baru (x jarak lurus)", "cabang_maks_m": "Kabel baru terpanjang (m)",
    "rasio_jalur_maks": "Batas panjang jalur lewat feeder (x feeder baru)", "zona_batas": "Lebar zona 'perlu ditinjau'",
    "faktor_tiang_eksisting": "Bobot biaya: menumpang tiang yang ada", "faktor_akses": "Bobot biaya: sambungan ke jaringan",
    "faktor_bebas": "Bobot biaya: garis bantu", "faktor_garis_bantu": "Perkiraan panjang nyata garis bantu (x)",
    "akses_maks_m": "Jarak terjauh ke jalan atau kabel (m)", "sambung_kabel_m": "Dua kabel dianggap satu tiang dalam (m)",
    "sambung_jalan_m": "Jarak tiang ke jalan (m)", "rapat_m": "Jarak antar calon titik sambung (m)",
    "faktor_jalur_feeder": "Perkiraan panjang feeder bila jalurnya tidak tersambung di data (x)",
    "core_cabang": "Ukuran kabel cabang ke FDT (core)", "core_feeder_baru": "Ukuran feeder baru (core)",
    "stub_144_m": "Panjang kabel 144C dari OTB (m)", "closure_tap": "Ukuran closure di titik sambung (core)",
    "slack_m": "Slack per ujung kabel (m)", "pop_maks_m": "Jarak POP terjauh (m)",
    "fiber_db_km": "Redaman kabel (dB/km)", "splitter_fdt_db": "Redaman splitter 1:4 (dB)",
    "splitter_fat_db": "Redaman splitter 1:8 (dB)", "konektor_n": "Jumlah konektor", "konektor_db": "Redaman per konektor (dB)",
    "splice_db": "Redaman per sambungan fusi (dB)", "margin_db": "Margin cadangan (dB)",
    "kelas_olt_db": "Batas redaman perangkat GPON (dB)", "distribusi_km": "Panjang distribusi ke pelanggan (km)",
    "biaya_colo_cable": "Biaya relatif colo cable per meter", "biaya_colo_pole": "Biaya relatif colo pole per meter",
    "biaya_new_infra": "Biaya relatif new infra per meter", "margin_wajib": "Margin cadangan menjadi syarat tolak",
    "tulis_kmz_analisis": "Tulis KMZ bahan tinjauan (_ANALISIS)",
    "tulis_hanger": "Tulis titik hanger/slack baru", "tulis_otb_eksisting": "Tulis titik OTB Existing",
    "kabel_dari_sisa_tube": "Ukuran kabel baru dari sisa tube", "batas_tube_kabel_48": "Sisa tube maksimum untuk kabel 48",
    "closure_utama_m": "Closure existing diutamakan sebagai titik sambung (m)",
    "toleransi_48f_m": "FDT dekat (<= 4 km) mendahulukan jalur 48F T9-T12 bila selisih kabel paling banyak (m)",
    "tulis_route_existing": "Buat folder Informasi Route Existing",
    "gabung_proyek": "Satu berkas hasil per proyek",
    "arah_utara_selatan": "Feeder searah utara/selatan dengan FDT", "toleransi_utara_selatan_m": "Toleransi utara/selatan (m)",
}
JENIS_ID = {"PDF": "Aturan engineering (PDF 11-11-2026)", "STANDAR": "Standar", "DATA": "Dari desain nyata", "KEBIJAKAN": "Kebijakan", "KEBIJAKAN+DATA": "Kebijakan dan desain nyata"}

PENJELASAN_EN = {
    "kabel_dari_sisa_tube": ("Branch cable size from tubes carried (priority)", "On (default, reviewer revision of 23 Nov "
                             "2026): the new cable from the feeder to the FDT is 48 fibres when it carries at most the set "
                             "number of tubes (a 48-fibre cable holds 4 tubes), otherwise 96; the first FDT of a project "
                             "carries the tubes of the whole project. The 4 km rule then picks the tube group and sizes new "
                             "feeders. Off: the cable size follows the route length only."),
    "tolak_jalur_memutar": ("Reject a feeder whose route is much longer than a new feeder", "Off (default, reviewer rule "
                            "of 18 Nov 2026): an existing feeder that still has a free tube is used; a long route is only "
                            "noted. On: the rule of versions 1.4.x, the feeder is rejected when its route is over the "
                            "route limit times a new feeder."),
    "feeder_baru_ikut_jarak": ("New feeder cable 48/96 fibres by distance", "On (default): after the closure 144, a new "
                               "feeder continues with a 48-fibre cable when the POP-to-FDT route is within the 48/96-fibre "
                               "distance limit, and a 96-fibre cable when it is longer. Off: always the new feeder cable "
                               "size."),
    "proyek_satu_feeder": ("Design the FDTs of one project together", "On (default): the FDTs in one project file are "
                           "designed together. An existing feeder is used only if it has enough free tubes for all of "
                           "them, and the next FDTs follow the feeder of the first, so one cluster is not split between "
                           "a full feeder and a new feeder."),
    "proyek_jarak_maks_m": ("Furthest FDT of one project (m)", "FDTs in one file that are further apart than this are "
                            "treated as separate projects."),
    "batas_tube_kabel_48": ("Tubes for a 48-fibre cable", "Largest number of tubes a new cable carries and still is 48 "
                            "fibres; with more tubes it is 96 fibres."),
    "gabung_proyek": ("One result file per project", "On (default): FDTs of one project (same file, close together, same "
                      "feeder) become one result file with one route folder (for example F1_T2-T3), as in the compilation; "
                      "the later FDTs tap the first FDT's new cable, so there are no parallel cables. Off: one file per FDT."),
    "tulis_route_existing": ("Existing routes info (NAME, DESCR2)", "On: the KMZ gets the 'Informasi Route Existing' "
                             "folder and QGIS the 'Existing routes used' layer (inventory cables the route rides on). "
                             "Off: this part is skipped entirely, which is faster. When you press Run, Tembuku asks "
                             "unless a choice was remembered; 'Restore default values' makes it ask again."),
    "toleransi_48f_m": ("Near FDTs prefer the 48F path, T9-T12 (m)", "Rule 2: an FDT within 4 km of the POP uses the "
                        "48F path (T9-T12) when its new cable is at most this many metres longer than the nearest option "
                        "on the 96F path (T1-T8), so T1-T8 stay free for far FDTs. 0 = off."),
    "closure_utama_m": ("Prefer an existing closure as the tap (m)", "Reviewer revision of 23 Nov 2026: tapping at a "
                        "slack is allowed, but an existing closure comes first. A closure on the same cable is used when "
                        "its new cable is at most this many metres longer than the best tap."),
    "arah_utara_selatan": ("Feeder north/south as the FDT", "On (default): an FDT north of the POP only uses a feeder "
                           "that leaves the POP northward, an FDT south of the POP only a feeder that leaves southward."),
    "toleransi_utara_selatan_m": ("North/south tolerance (m)", "An FDT or feeder less than this far north or south of "
                                  "the POP counts as level with the POP, and the north/south rule is not applied."),
    "tulis_hanger": ("Write new hanger/slack points", "On: write new hanger/slack points every 'hanger distance', at the "
                     "tap and at the FDT (default on, as in the APD template and version 1.4.4)."),
    "tulis_otb_eksisting": ("Write the OTB Existing point", "On (default): write 'OTB Existing' and OLT points at the POP "
                            "when an existing feeder is reused, marking where the cable starts (as in version 1.4.4)."),
    "tulis_kmz_analisis": ("Write the _ANALISIS review KMZ", "On: also write a companion KMZ ending in _ANALISIS with the "
                           "candidates, tap points and helper lines. Off (default): the same material is in the HTML "
                           "report and the QGIS layers."),
    "biaya_colo_cable": ("Cost: existing feeder cable (per m)", "Relative cost per metre of riding the existing feeder cable "
                         "from the POP to the tap (colo cable). Reviewer rule of 16 Nov 2026: 1."),
    "biaya_colo_pole": ("Cost: new cable on existing poles (per m)", "Relative cost per metre of new cable hung on existing "
                        "poles (colo pole). Reviewer rule: 20 times colo cable."),
    "biaya_new_infra": ("Cost: new cable on new poles (per m)", "Relative cost per metre of new cable on new poles (new "
                        "infra). Reviewer rule: 5 times colo pole. Qualifying candidates are ranked from the cheapest."),
    "margin_wajib": ("Reject on the reserve margin", "Off (default): component losses are already the maximum standard "
                     "values, so a candidate is rejected only when the loss without the reserve margin is over the GPON "
                     "class limit; a thin reserve is flagged for site measurement. On: the reserve margin is a hard limit."),
    "radius_cari_m": ("Search radius (m)", "How far around each FDT to look for an existing feeder. The longest branch "
                      "in the real designs is 1,466 m."),
    "tube_per_fdt": ("Tubes per FDT", "Each FDT uses one whole tube (12 fibres)."),
    "mode_kapasitas": ("Capacity mode", "'tube' = one whole tube per FDT; 'core' = one fibre per 1:4 splitter."),
    "produk_feeder": ("Inventory cable products that may be tapped", "Empty (default): cables of the cable inventory are "
                      "existing pole routes only; free tubes come from the feeder design compilation alone (engineering "
                      "rule of 11 Nov 2026). Enter product types (comma separated, e.g. FTTH) only when the inventory "
                      "records verified spare fibres."),
    "tube_kelompok_96": ("144F tubes for the 96F branch", "Tube numbers of the 144F trunk that are branched through the "
                         "96F cable (T1-T8). The T number of a compilation folder is this tube number."),
    "tube_kelompok_48": ("144F tubes for 48F branches", "Tube numbers of the 144F trunk that are branched through a 48F "
                         "cable from the closure 144 at the POP (T9-T12). One FDT uses one tube; the lowest free number "
                         "is proposed."),
    "batas_48f_km": ("48/96-fibre distance limit (km)", "Reviewer rule of 18 Nov 2026: up to this POP-to-FDT route length "
                     "the FDT is fed by a 48-fibre cable (48F branch, tubes T9-T12); beyond it by a 96-fibre cable (96F, "
                     "tubes T1-T8). Also sets the size of the new cable to the FDT and of a new feeder. Default 4 km "
                     "(was 6 km)."),
    "pola_slack_144": ("144F length by feeder slack pattern", "New feeder: the 144F cable ends in the slack window of its "
                       "feeder number (F01 100-250 m, F02 150-300 m, +50 m per feeder; the middle is used, at most 750 m). "
                       "Off = use the fixed stub length."),
    "maks_144_m": ("Longest 144F cable (m)", "Maximum length of the 144F cable from the POP."),
    "closure_lubang_maks": ("Cable holes per closure", "One input plus at most five outputs. A full existing closure is "
                            "not used as a tap point."),
    "tulis_tiang": ("Write new pole points to the design KMZ", "Off by default: designers mark new-pole stretches with "
                    "New Infra lines and never place pole points (0 of 46 designs), so pole points could be counted twice "
                    "by a bill-of-materials tool. The pole estimate stays in the New Infra description and the review KMZ."),
    "tiang_m": ("New pole spacing (m)", "Distance between new poles on new-infra stretches."),
    "toleransi_slack_antar_m": ("Tolerance for preferring a tap at existing slack (m)", "Engineering rule 3.3: slack must come "
                                "from the compilation and no new slack is made. A candidate whose tap is at an existing "
                                "slack, closure or cable end is preferred when it passes every check and its new cable is "
                                "at most this much longer (or 15 %). Default 600 m: a mid-span closure can still be built "
                                "(manufacturers' mid-span access practice), so kilometres of extra cable to reach a slack "
                                "are not worth it; mid-cable taps are flagged for review. 6000 = follow the rule literally."),
    "slack_min_kabel_m": ("Slack preference from new cable length (m)", "The preference for a tap at an existing slack "
                          "applies only when the best candidate's new cable is at least this long. An FDT right next to "
                          "the feeder is joined near the FDT, as in real designs."),
    "kelas_jalan_hindari": ("Road classes to avoid", "OpenStreetMap road classes not used for new cable routes "
                            "(comma separated). The engineering rules ask to avoid footways and motorways."),
    "kelas_seberang": ("Road classes for 9 m crossing poles", "Road classes counted as a crossing that needs 9 m poles on "
                       "both sides. Service roads, living streets and tracks are not counted."),
    "utamakan_aturan_6km": ("Prefer the tube group of the 48/96 distance rule", "Candidates whose tube group fits the "
                            "distance rule (within the limit: 48F branch T9-T12; beyond: 96F cable T1-T8) are preferred; "
                            "others are used only when none fits. Default No: optical loss depends on route length, not "
                            "fibre count (ITU-T G.652, G.984.2), and on 213 designs in 4 cities the F/T folder matched "
                            "54 % with No vs 36 % with Yes. A 48F branch beyond the limit is still rejected."),
    "koridor_min": ("Minimum share of the route on the feeder's own corridor", "A new 48F branch from the closure 144 is "
                    "used only when at least this share of its route follows that feeder's own cables or poles "
                    "(direction fit of the feeder to the cluster)."),
    "tap_slack_m": ("Tap-to-slack distance (m)", "A tap point this close to an existing slack or closure is treated as "
                    "being at it (0-5 m strong, 5-10 m to check)."),
    "tap_slack_toleransi_m": ("Tolerance for moving the tap to a slack (m)", "The tap point is moved to the nearest "
                              "existing slack or closure when the new cable gets at most this much longer."),
    "hanger_m": ("Hanger spacing (m)", "Distance between hanger/slack points along the new cable, from the start of the pull."),
    "detour_lurus_maks_m": ("Detour check only below (m)", "The detour limit is applied only when the straight distance "
                            "from the tap to the FDT is shorter than this; long branches follow roads and detour more."),
    "core_feeder_min": ("Smallest feeder size (fibres)", "Cables with fewer fibres are treated as distribution cables, "
                        "not feeders."),
    "core_per_tube": ("Fibres per tube", "Fibre colour code ANSI/TIA-598-D: 12 fibres per tube."),
    "cadangan_tube": ("Reserved tubes", "Tubes to keep free in a feeder after this FDT is added."),
    "pakai_spare_kosong": ("Show cables with unknown spare", "Cables without a spare count are shown as 'not verified' "
                           "candidates; they are never accepted automatically."),
    "cos_arah_min": ("Direction limit (cosine of the angle)", "How closely the feeder must point toward the FDT, seen "
                     "from the POP: 1 = exactly toward it, 0.5 = up to 60 degrees off (default)."),
    "jarak_dekat_m": ("'Very close' distance (m)", "If the FDT is this close to a cable, direction does not matter."),
    "detour_maks": ("Maximum detour", "New cable length divided by the straight distance from tap to FDT."),
    "cabang_maks_m": ("Longest new branch (m)", "Longest new cable from the tap to the FDT that still makes sense."),
    "rasio_jalur_maks": ("Longest route through a feeder (x a new feeder)", "Reuse a feeder only if (POP-to-tap + new cable) is at most this many times "
                         "a new feeder straight from the POP. Calibrated on 17 real designs. Since 1.5.0 it rejects only "
                         "when 'Reject a feeder whose route is much longer' is on."),
    "zona_batas": ("'Please review' band", "Results this close to the route limit above are marked 'please review' so "
                   "a designer checks both options."),
    "faktor_tiang_eksisting": ("Cost factor: existing poles", "Relative cost per metre of running along existing "
                               "poles (lower = preferred)."),
    "faktor_akses": ("Cost factor: access link", "Relative cost of the short straight link from an FDT or POP to the "
                     "nearest road or cable."),
    "faktor_bebas": ("Cost factor: helper line", "Relative cost of a straight helper line where no road or cable data "
                     "exists (must be redrawn by hand)."),
    "faktor_garis_bantu": ("Helper line length factor", "Real length of a straight helper line is estimated as this "
                           "many times the straight distance."),
    "akses_maks_m": ("Longest access link (m)", "Maximum distance from an FDT or POP to the nearest road or cable."),
    "sambung_kabel_m": ("Cable join distance (m)", "Two cables closer than this are treated as the same pole line."),
    "sambung_jalan_m": ("Cable-to-road join (m)", "Poles stand beside the road, within this distance of its centre."),
    "rapat_m": ("Tap point spacing (m)", "Distance between candidate tap points along a cable."),
    "faktor_jalur_feeder": ("Feeder path factor", "If the cable path from POP to tap is broken in the data, its length "
                            "is estimated as this many times the straight distance."),
    "core_cabang": ("New branch cable size", "Fibre count of the new cable from the tap to the FDT."),
    "core_feeder_baru": ("New feeder cable size", "Fibre count of a new feeder from the POP."),
    "stub_144_m": ("144-fibre stub length (m)", "Length of the 144-fibre cable from the OTB to the first closure."),
    "closure_tap": ("Closure at the tap", "'auto' = the size of the tapped cable (144/96/48; an existing closure is reused "
                    "when the tap is at one), or a fixed size such as 96."),
    "slack_m": ("Slack per cable end (m)", "Spare cable left at each end for splicing: at least 10 m (ITU-T L.163, 11/2018)."),
    "pop_maks_m": ("Furthest POP (m)", "A POP serves an FDT only within this distance. GPON physical reach is 10 or "
                   "20 km (ITU-T G.984.1)."),
    "fiber_db_km": ("Fibre loss (dB/km)", "Maximum cabled loss of G.652.D fibre, 0.40 dB/km at 1310-1625 nm "
                    "(ITU-T G.652, 08/2024). 1310 nm upstream is the worst case."),
    "splitter_fdt_db": ("1:4 splitter loss (dB)", "Maximum insertion loss of a 1:4 splitter, 7.4 dB (ITU-T G.9940, "
                        "12/2023, Table I.1)."),
    "splitter_fat_db": ("1:8 splitter loss (dB)", "Maximum insertion loss of a 1:8 splitter, 10.5 dB (ITU-T G.9940, "
                        "12/2023, Table I.1)."),
    "konektor_n": ("Number of connectors", "Connector pairs on the path: OLT, ODF, FDT and FAT."),
    "konektor_db": ("Loss per connector (dB)", "Maximum loss of a single-fibre connector, 0.5 dB (ITU-T G.671, 11/2025)."),
    "splice_db": ("Loss per splice (dB)", "Typical fusion splice loss, 0.15 dB (ITU-T G.671, note 9)."),
    "margin_db": ("System margin (dB)", "Reserve for repairs, extra splices, ageing and temperature. The standards ask "
                  "for 'a suitable margin' without a fixed number; 3 dB is a design policy."),
    "kelas_olt_db": ("Optical budget limit (dB)", "GPON class B+ allows 13 to 28 dB of loss (ITU-T G.984.2, 08/2019). "
                     "Use 32 for class C+ optics."),
    "distribusi_km": ("Distribution length (km)", "Distance from the FDT to the furthest customer, used in the optical "
                      "budget."),
}
