# Clean Code Analyzer DSL

## 1. Identitas Proyek
<<<<<<< HEAD
- **Nama DSL:** Clean Code Analyzer DSL
- **Nama Kelompok:** Septian Fakhrul Hikam(251524087)
- **Anggota Kelompok:**
  - Anggota 1: Septian Fakhrul Hikam — NIM: 251524087 *(Grammar, Standar Acuan & Dokumentasi)*
  - Anggota 2: Khalifah Muhammad Farras — NIM: 251524073 *(Parser, Semantik, Analyzer & Pengujian)*
- **Kelas:** 2C
- **Topik DSL:** Memvalidasi aturan penulisan kode berdasarkan prinsip Clean Code.


## 2. Latar Belakang dan Tujuan
### Latar Belakang
Dalam pengembangan perangkat lunak menggunakan Python, kualitas kode tidak hanya ditentukan oleh kebenaran fungsional program, tetapi juga keterbacaan (*readability*), kemudahan pemeliharaan (*maintainability*), serta kepatuhan terhadap standar penulisan kode. Pada praktiknya, tim pengembang—terutama mahasiswa atau pengembang pemula—sering menulis kode dengan penamaan yang tidak konsisten, fungsi yang terlalu panjang atau memiliki terlalu banyak parameter, *magic numbers*, maupun penanganan galat (*error handling*) yang tidak aman seperti `bare except`.

Konfigurasi *linter* konvensional sering kali tersebar di berbagai file konfigurasi teknis yang kurang ekspresif dan tidak langsung mencerminkan aturan *Clean Code* maupun *PEP 8* dalam bentuk deklaratif yang mudah dibaca oleh seluruh anggota tim. Oleh karena itu, dibutuhkan sebuah **Domain-Specific Language (DSL)** yang ringkas, deklaratif, dan mudah dipahami untuk mendefinisikan aturan kualitas kode serta memvalidasi kode sumber Python secara otomatis.

### Tujuan
1. Menyediakan bahasa deklaratif (`.ccdsl`) untuk mendefinisikan paket aturan (*ruleset*) kualitas kode Python berdasarkan standar **Clean Code** dan **PEP 8**.
2. Memudahkan pengembang atau pengajar/reviewer dalam menyesuaikan ambang batas (*threshold*) metrik kode (panjang fungsi, jumlah parameter, kedalaman *nesting*, panjang baris) serta konvensi penamaan dan larangan *code smell*.
3. Mengimplementasikan *parser* menggunakan **Lark**, validasi semantik aturan DSL, dan penganalisis statis berbasis **Python AST** untuk mendeteksi pelanggaran pada file Python (`.py`).

## 3. Praktik atau Standar Acuan
- **Nama standar/praktik:**
  1. *Clean Code* (Robert C. Martin, 2008)
  2. *PEP 8 – Style Guide for Python Code*
- **Sumber referensi:**
  1. Martin, R. C. (2008). *Clean Code: A Handbook of Agile Software Craftsmanship*. Prentice Hall.
  2. Van Rossum, G., Warsaw, B., & Coghlan, N. (2001–sekarang). *PEP 8 – Style Guide for Python Code*. Python Software Foundation (`https://peps.python.org/pep-0008/`).
- **Ketentuan yang digunakan:**
  - **Clean Code:**
    - *Meaningful Names*: nama fungsi, kelas, variabel, dan konstanta harus deskriptif dan bermakna (menghindari nama terlalu pendek atau tidak informatif).
    - *Functions*: fungsi berukuran kecil (batas jumlah baris), memiliki jumlah parameter terbatas, serta tidak memiliki *nesting* kontrol alur yang terlalu dalam.
    - *Error Handling*: menghindari `bare except` (`except:`) yang menangkap semua eksepsi tanpa kejelasan jenis error.
    - *Magic Numbers*: menghindari penggunaan angka literal mentah secara langsung di dalam logika fungsi/ekspresi tanpa konstanta bernama.
  - **PEP 8:**
    - *Naming Conventions*: fungsi dan variabel menggunakan `snake_case`, kelas menggunakan `PascalCase` (`CapWords`), dan konstanta menggunakan `UPPER_CASE`.
    - *Maximum Line Length*: batas panjang baris standar (misalnya maksimal 79 karakter).
- **Alasan pemilihan acuan:**
  *Clean Code* dan *PEP 8* merupakan dua rujukan utama yang paling luas digunakan dan diakui secara industri maupun akademik untuk menjaga kualitas dan konsistensi kode Python. Kombinasi keduanya mencakup aspek desain struktur kode (*Clean Code*) sekaligus konvensi gaya penulisan idiomatis Python (*PEP 8*), sehingga sangat tepat dijadikan dasar aturan pada *Clean Code Analyzer DSL*.

## 4. Rancangan DSL
### Karakteristik DSL
- **Jenis DSL:** Eksternal (*External Declarative DSL*) dengan ekstensi file aturan `.ccdsl`.
- **Paradigma:** Deklaratif — pengguna cukup menuliskan *apa* aturan kualitas kode yang ingin diberlakukan di dalam blok `ruleset "<nama>" { ... }`, tanpa perlu menulis logika traversal AST secara manual.
- **Komponen Aturan Utama:**
  - `use`: mendeklarasikan standar acuan yang diaktifkan (misalnya `clean_code`, `pep8`).
  - `naming`: menentukan konvensi penamaan target (fungsi, kelas, variabel, konstanta) serta panjang minimum nama.
  - `limit`: menetapkan batas numerik metrik kode (misalnya panjang baris, panjang fungsi, jumlah parameter, kedalaman *nesting*).
  - `forbid`: melarang pola *anti-pattern* atau *code smell* tertentu (misalnya `magic_numbers`, `bare_except`).

### Pengguna Target
1. **Mahasiswa / Tim Pengembang Python:** untuk menjaga standar penulisan kode proyek agar seragam, bersih, dan mudah di-review.
2. **Dosen / Code Reviewer:** untuk mendefinisikan kriteria pemeriksaan kualitas kode tugas pemrograman secara eksplisit dan otomatis.

### Ruang Lingkup DSL
- **Dalam ruang lingkup:**
  - Mendefinisikan satu atau lebih aturan di dalam blok `ruleset` menggunakan sintaks DSL yang diparsing oleh Lark.
  - Validasi semantik terhadap file `.ccdsl` (misalnya deteksi duplikasi aturan, nilai ambang batas tidak valid/negatif, atau tipe aturan yang tidak dikenal).
  - Analisis statis terhadap file kode sumber Python (`.py`) menggunakan modul `ast` Python dan pembacaan baris kode, lalu melaporkan daftar pelanggaran beserta nomor barisnya.
- **Di luar ruang lingkup:**
  - Pengubahan kode Python secara otomatis (*auto-formatting* / *auto-refactoring*).
  - Analisis semantik lintas-file (*cross-module type checking*) atau eksekusi program Python target (*dynamic analysis*).

*(Dokumentasi lengkap pemetaan standar dan spesifikasi awal DSL dapat dilihat pada [docs/rancangan-dsl.md](docs/rancangan-dsl.md).)*

## 5. Grammar DSL
Tuliskan grammar DSL menggunakan format Lark.

## 6. Rules dan Semantic Analysis
Jelaskan aturan validasi dan proses semantic analysis yang diterapkan.

## 7. Implementasi
Jelaskan implementasi DSL menggunakan Python dan Lark.

## 8. Pengujian
Sertakan test cases yang valid dan tidak valid beserta hasil pengujiannya.

## 9. Kesimpulan
Jelaskan hasil dan keterbatasan DSL yang dikembangkan.

## 10. Referensi
Cantumkan seluruh sumber yang digunakan.
=======
- **Nama DSL:** Clean Code Analyzer DSL (`ccdsl`)
- **Nama Kelompok:** [Isi Nama Kelompok]
- **Anggota Kelompok:**
  1. Khalifah M. Farras – 251524073
  2. Septian Fakhrul Hikam – 251524087
- **Kelas:** Kelas 2C
- **Topik DSL:** Clean Code Analyzer DSL – Memvalidasi aturan penulisan kode berdasarkan prinsip Clean Code

## 2. Latar Belakang dan Tujuan
Pada proyek perangkat lunak berskala kecil maupun besar, kualitas kode sering menurun karena penamaan yang tidak konsisten, fungsi terlalu panjang, kedalaman percabangan (*nesting*) berlebihan, serta penanganan error yang diabaikan (`except: pass`). Alat linter umum sering memiliki konfigurasi yang rumit bagi pemula.

Tujuan pengembangan **Clean Code Analyzer DSL** adalah menyediakan bahasa deklaratif sederhana yang mudah dibaca manusia untuk:
1. Mendefinisikan aturan validasi Clean Code secara terstruktur.
2. Melakukan pemeriksaan sintaks dan semantik terhadap aturan yang ditulis.
3. Menganalisis file kode Python (`.py`) secara otomatis berdasarkan aturan yang didefinisikan dalam DSL.

## 3. Praktik atau Standar Acuan
- **Nama standar/praktik:**
  1. *Clean Code: A Handbook of Agile Software Craftsmanship* (Robert C. Martin, 2008)
  2. *PEP 8 – Style Guide for Python Code* (Python Software Foundation)
- **Sumber referensi:**
  - Martin, R. C. (2008). *Clean Code: A Handbook of Agile Software Craftsmanship*. Prentice Hall.
  - Python Software Foundation. *PEP 8 – Style Guide for Python Code* (https://peps.python.org/pep-0008/).
- **Ketentuan yang digunakan:**
  - *Meaningful Names* (Bab 2 Clean Code): nama deskriptif, panjang minimal wajar, hindari nama 1 karakter di luar counter loop.
  - *Functions* (Bab 3 Clean Code): fungsi ringkas (`function_lines` ≤ 20), sedikit parameter (`function_params` ≤ 3), dan kedalaman *nesting* rendah (`nesting_depth` ≤ 3).
  - *Error Handling* (Bab 7 Clean Code): melarang blok `except` kosong (`empty_except`).
  - *Naming Conventions & Line Length* (PEP 8): `snake_case` untuk fungsi/variabel, `PascalCase` untuk class, `UPPER_SNAKE_CASE` untuk konstanta, serta batas panjang baris (`line_length`, contoh 79–88 karakter).
- **Alasan pemilihan acuan:** Kedua acuan tersebut merupakan standar industri yang paling banyak digunakan untuk menjaga keterbacaan, konsistensi, dan kemudahan pemeliharaan kode.

## 4. Rancangan DSL
- **Karakteristik:** Deklaratif, ringkas, *human-readable*, dan berbasis blok `ruleset { ... }`.
- **Target Pengguna:** Mahasiswa, pengembang pemula, dan *reviewer* kode yang ingin mendefinisikan standar kualitas kode dengan cepat.
- **Ruang Lingkup:** Memvalidasi file aturan ber-ekstensi `.ccdsl` dan menganalisis kode sumber Python (`.py`) menggunakan modul bawaan `ast`.

## 5. Grammar DSL
Definisi lengkap terdapat pada file [`grammar.lark`](grammar.lark):

```lark
start: ruleset

ruleset: "ruleset" ESCAPED_STRING "{" rule* "}"

rule: rule_enabled
    | rule_naming
    | rule_limit
    | rule_flag

rule_enabled: "use" RULE_NAME "severity" SEVERITY ";"
rule_naming: "naming" TARGET_KIND "must_be" NAMING_STYLE ["severity" SEVERITY] ";"
rule_limit: "limit" MAX_METRIC "max" INT ["severity" SEVERITY] ";"
          | "limit" MIN_METRIC "min" INT ["severity" SEVERITY] ";"
rule_flag: "forbid" FORBID_ITEM ["severity" SEVERITY] ";"

RULE_NAME: "meaningful_names" | "small_functions" | "no_empty_except" | "clean_lines"
TARGET_KIND: "function" | "class" | "variable" | "constant"
NAMING_STYLE: "snake_case" | "PascalCase" | "UPPER_SNAKE_CASE" | "camelCase"
MAX_METRIC: "function_lines" | "function_params" | "nesting_depth" | "line_length"
MIN_METRIC: "name_length"
FORBID_ITEM: "empty_except" | "magic_number" | "single_char_name"
SEVERITY: "error" | "warning" | "info"
```

## 6. Rules dan Semantic Analysis
Validasi semantik yang dijalankan pada file DSL sebelum analisis kode:
1. Nama `ruleset` tidak boleh kosong.
2. Tidak boleh ada duplikasi aturan `use`, `naming` per target, `limit` per metrik, maupun `forbid` per item.
3. Nilai `limit` wajib berupa bilangan bulat lebih dari `0`.
4. Nilai `limit line_length` minimal `20` karakter agar masuk akal.

Detail lengkap dijelaskan pada [`rancangan_dsl/docs.md`](rancangan_dsl/docs.md).

## 7. Implementasi
Implementasi berada pada [`main.py`](main.py) menggunakan **Python 3** dan **Lark** (parser LALR):
1. `CleanCodeDSLTransformer`: mengubah *parse tree* Lark menjadi struktur dictionary.
2. `validate_ruleset_semantics()`: memeriksa kesalahan semantik aturan DSL.
3. `analyze_python_file()`: memeriksa kode `.py` menggunakan `ast` terhadap seluruh aturan aktif dan menampilkan laporan temuan beserta ringkasan jumlah `error`, `warning`, dan `info`.

Cara menjalankan:
```bash
pip install lark
python main.py test_cases/rules_valid.ccdsl test_cases/sample_violations.py
```

## 8. Pengujian
Skenario pengujian lengkap (valid, *syntax error*, *semantic error*, kode bersih, dan kode melanggar aturan) tersedia pada [`test_cases/test_cases.md`](test_cases/test_cases.md).

## 9. Kesimpulan
Clean Code Analyzer DSL berhasil memodelkan aturan Clean Code dan PEP 8 ke dalam sintaks deklaratif yang sederhana menggunakan Lark, lengkap dengan validasi semantik dan analyzer kode Python berbasis AST. Keterbatasan saat ini adalah analyzer baru mendukung target bahasa Python dan deteksi *magic number* hanya memeriksa angka literal pada operasi perbandingan.

## 10. Referensi
1. Martin, R. C. (2008). *Clean Code: A Handbook of Agile Software Craftsmanship*. Prentice Hall.
2. Python Software Foundation. *PEP 8 – Style Guide for Python Code*. https://peps.python.org/pep-0008/
3. Lark Parser Documentation. https://lark-parser.readthedocs.io/
>>>>>>> 4c4fd0b43c33f0d854cc7768fc9631a9fdc3d768
