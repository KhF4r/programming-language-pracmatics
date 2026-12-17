# Rancangan DSL & Pemetaan Standar Acuan
**Proyek:** Clean Code Analyzer DSL (`ccdsl`)  
**Kelas:** 2C  
**Kelompok:** [Isi Nama Kelompok]

---

## 1. Ringkasan Konsep DSL
**Clean Code Analyzer DSL** adalah bahasa spesifik domain (*external declarative DSL*) yang dirancang untuk mendefinisikan aturan pemeriksaan kualitas kode Python. Pengguna menuliskan konfigurasi aturan ke dalam file berekstensi `.ccdsl` dengan blok utama `ruleset`, yang kemudian diparsing menggunakan **Lark**, divalidasi secara semantik, dan dijalankan terhadap kode sumber Python (`.py`) menggunakan **Python AST Analyzer**.

---

## 2. Pemetaan Standar Acuan ke Aturan DSL

Seluruh aturan dalam DSL diturunkan secara langsung dari dua acuan utama: **Clean Code (Robert C. Martin, 2008)** dan **PEP 8 (Python Style Guide)**.

### 2.1 Tabel Pemetaan Standar ke Konstruksi DSL

| Standar Acuan | Konsep / Ketentuan Acuan | Kategori Aturan DSL | Contoh Konstruksi Aturan DSL | Target Pemeriksaan di Python |
| :--- | :--- | :--- | :--- | :--- |
| **Clean Code & PEP 8** | Aktivasi kategori aturan standar & tingkat keparahan | `use` | `use meaningful_names severity warning;` <br> `use small_functions severity warning;` <br> `use no_empty_except severity error;` <br> `use clean_lines severity info;` | Menentukan kategori aturan aktif dan level pelaporan (`error` / `warning` / `info`) |
| **PEP 8** | Penamaan fungsi dan variabel harus `snake_case` | `naming` | `naming function must_be snake_case severity error;` <br> `naming variable must_be snake_case severity warning;` | `FunctionDef.name`, `Name.id` pada assignment |
| **PEP 8** | Penamaan kelas harus `PascalCase` (`CapWords`) | `naming` | `naming class must_be PascalCase severity error;` | `ClassDef.name` |
| **PEP 8** | Penamaan konstanta modul harus `UPPER_SNAKE_CASE` | `naming` | `naming constant must_be UPPER_SNAKE_CASE severity warning;` | Assignment konstanta tingkat modul |
| **Clean Code** | *Meaningful Names*: hindari nama sangat pendek/satu huruf | `limit` / `forbid` | `limit name_length min 3 severity warning;` <br> `forbid single_char_name severity warning;` | Panjang identifier variabel/fungsi/argumen |
| **PEP 8** | Batas panjang baris maksimal | `limit` | `limit line_length max 88 severity info;` | Panjang karakter per baris pada file `.py` |
| **Clean Code** | *Functions*: fungsi harus kecil & ringkas | `limit` | `limit function_lines max 20 severity warning;` | Selisih `end_lineno - lineno` pada `FunctionDef` |
| **Clean Code** | *Functions*: jumlah argumen/parameter fungsi terbatas | `limit` | `limit function_params max 3 severity warning;` | Jumlah argumen pada `FunctionDef.args` |
| **Clean Code** | *Functions*: hindari blok bersarang (*nesting*) terlalu dalam | `limit` | `limit nesting_depth max 3 severity warning;` | Kedalaman `If`, `For`, `While`, `With`, `Try` di dalam fungsi |
| **Clean Code** | *Magic Numbers*: hindari angka literal mentah di logika kode | `forbid` | `forbid magic_number severity info;` | Literal `Constant` bertipe `int`/`float` di dalam fungsi/ekspresi |
| **Clean Code** | *Error Handling*: hindari `except:` tanpa tipe eksepsi | `forbid` | `forbid empty_except severity error;` | `ExceptHandler` dengan `type is None` |

---

## 3. Spesifikasi Sintaks DSL (Selaras dengan `grammar.lark`)

### 3.1 Struktur Umum Blok
Sebuah file `.ccdsl` mendefinisikan satu blok `ruleset` dengan nama bertanda kutip (`ESCAPED_STRING`) dan daftar pernyataan aturan di dalam kurung kurawal `{ ... }`:

```text
# Clean Code Analyzer Ruleset Standar (Clean Code + PEP 8)
ruleset "StandarCleanCode" {
    # Aktivasi kategori aturan
    use meaningful_names severity warning;
    use small_functions severity warning;
    use no_empty_except severity error;
    use clean_lines severity info;

    # Aturan penamaan (PEP 8)
    naming function must_be snake_case severity error;
    naming class must_be PascalCase severity error;
    naming variable must_be snake_case severity warning;
    naming constant must_be UPPER_SNAKE_CASE severity warning;

    # Batasan kuantitatif (Clean Code)
    limit function_lines max 20 severity warning;
    limit function_params max 3 severity warning;
    limit nesting_depth max 3 severity warning;
    limit line_length max 88 severity info;
    limit name_length min 3 severity warning;

    # Larangan praktik buruk (Code Smell)
    forbid empty_except severity error;
    forbid magic_number severity info;
    forbid single_char_name severity warning;
}
```

### 3.2 Jenis Pernyataan (*Statements*)
1. **`use <RULE_NAME> severity <SEVERITY>;`**  
   - `<RULE_NAME>`: `meaningful_names`, `small_functions`, `no_empty_except`, `clean_lines`
   - `<SEVERITY>`: `error`, `warning`, `info`
2. **`naming <TARGET_KIND> must_be <NAMING_STYLE> [severity <SEVERITY>];`**  
   - `<TARGET_KIND>`: `function`, `class`, `variable`, `constant`
   - `<NAMING_STYLE>`: `snake_case`, `PascalCase`, `UPPER_SNAKE_CASE`, `camelCase`
3. **`limit <MAX_METRIC> max <INT> [severity <SEVERITY>];` atau `limit <MIN_METRIC> min <INT> [severity <SEVERITY>];`**  
   - `<MAX_METRIC>`: `function_lines`, `function_params`, `nesting_depth`, `line_length`
   - `<MIN_METRIC>`: `name_length`
4. **`forbid <FORBID_ITEM> [severity <SEVERITY>];`**  
   - `<FORBID_ITEM>`: `empty_except`, `magic_number`, `single_char_name`

### 3.3 Komentar
Komentar baris tunggal di dalam file `.ccdsl` menggunakan `# ...` (`SH_COMMENT`), sedangkan komentar di file `grammar.lark` menggunakan `// ...`.

---

## 4. Rancangan Validasi Semantik (Persiapan Sesi 3)
Selain validasi sintaks oleh `grammar.lark`, file `.ccdsl` perlu divalidasi secara semantik sebelum analisis kode Python dijalankan:
1. **Duplikasi Aturan (*Duplicate Rules*):**  
   Mencegah pendefinisian aturan yang sama lebih dari satu kali dalam satu `ruleset` (misalnya dua `limit function_params` atau dua `naming function`).
2. **Validasi Nilai Ambang Batas (*Threshold Validation*):**  
   Nilai `<INT>` pada `limit` harus positif (`> 0`) dan masuk akal (misalnya `min` `name_length` tidak boleh terlalu besar melebihi batas wajar, atau `line_length` terlalu kecil).
3. **Konsistensi Kategori & Aturan:**  
   Memastikan kombinasi aturan `use` dengan detail aturan (`naming`, `limit`, `forbid`) konsisten dan tidak saling bertentangan.

---

## 5. Rencana Alur Kerja & Integrasi Tim
1. **Sesi 1:** Penyusunan standar acuan, draf spesifikasi di `docs/rancangan-dsl.md`, dan pengisian `README.md` bagian 1–4.
2. **Sesi 2:** Finalisasi `grammar.lark` serta pembuatan `test_cases/rules_valid.ccdsl` dan `test_cases/rules_invalid_syntax.ccdsl`.
3. **Sesi 3:** Implementasi `main.py` (Lark transformer, semantic validator, AST analyzer) dan penambahan `test_cases/rules_invalid_semantic.ccdsl`.
4. **Sesi 4:** Penyiapan `sample_clean.py`, `sample_violations.py`, pencatatan hasil di `test_cases/test_cases.md`, finalisasi `README.md`, dan pengajuan Pull Request.
