# Rancangan DSL & Pemetaan Standar Acuan
**Proyek:** Clean Code Analyzer DSL (`ccdsl`)  
**Kelas:** 2C  
**Kelompok:** 

---

## 1. Ringkasan Konsep DSL
**Clean Code Analyzer DSL** adalah bahasa spesifik domain (*external declarative DSL*) yang dirancang untuk mendefinisikan aturan pemeriksaan kualitas kode Python. Pengguna menuliskan konfigurasi aturan ke dalam file berekstensi `.ccdsl` dengan blok utama `ruleset`, yang kemudian diparsing menggunakan **Lark**, divalidasi secara semantik, dan dijalankan terhadap kode sumber Python (`.py`) menggunakan **Python AST Analyzer**.

---

## 2. Pemetaan Standar Acuan ke Aturan DSL

Seluruh aturan dalam DSL diturunkan secara langsung dari dua acuan utama: **Clean Code (Robert C. Martin, 2008)** dan **PEP 8 (Python Style Guide)**.

### 2.1 Tabel Pemetaan Standar ke Konstruksi DSL

| Standar Acuan | Konsep / Ketentuan Acuan | Kategori Aturan DSL | Contoh Konstruksi Aturan DSL | Target Pemeriksaan di Python |
| :--- | :--- | :--- | :--- | :--- |
| **Clean Code & PEP 8** | Aktivasi profil standar acuan | `use` | `use "clean_code";` / `use "pep8";` | Menentukan basis standar aktif pada `ruleset` |
| **PEP 8** | Penamaan fungsi dan variabel harus `snake_case` | `naming` | `naming function is snake_case;` <br> `naming variable is snake_case;` | `FunctionDef.name`, `Name.id` pada assignment |
| **PEP 8** | Penamaan kelas harus `PascalCase` (`CapWords`) | `naming` | `naming class is PascalCase;` | `ClassDef.name` |
| **PEP 8** | Penamaan konstanta modul harus `UPPER_CASE` | `naming` | `naming constant is UPPER_CASE;` | Assignment tingkat modul huruf kapital / target konstanta |
| **Clean Code** | *Meaningful Names*: hindari nama sangat pendek/tidak bermakna | `naming` / `forbid` | `naming min_length = 3;` <br> `forbid short_names;` | Panjang identifier variabel/fungsi/argumen |
| **PEP 8** | Batas panjang baris maksimal (standar 79 karakter) | `limit` | `limit max_line_length = 79;` | Panjang karakter per baris pada file `.py` |
| **Clean Code** | *Functions*: fungsi harus kecil & ringkas | `limit` | `limit max_function_lines = 20;` | Selisih `end_lineno - lineno` pada `FunctionDef` |
| **Clean Code** | *Functions*: jumlah argumen/parameter fungsi terbatas | `limit` | `limit max_parameters = 3;` | Jumlah argumen pada `FunctionDef.args` |
| **Clean Code** | *Functions*: hindari blok bersarang (*nesting*) terlalu dalam | `limit` | `limit max_nesting = 3;` | Kedalaman `If`, `For`, `While`, `With`, `Try` di dalam fungsi |
| **Clean Code** | *Magic Numbers*: hindari angka literal mentah di logika kode | `forbid` | `forbid magic_numbers;` | Literal `Constant` bertipe `int`/`float` di dalam fungsi/ekspresi |
| **Clean Code** | *Error Handling*: hindari `except:` tanpa tipe eksepsi | `forbid` | `forbid bare_except;` | `ExceptHandler` dengan `type is None` |

---

## 3. Draf Spesifikasi Awal Sintaks DSL

### 3.1 Struktur Umum Blok
Sebuah file `.ccdsl` mendefinisikan satu blok `ruleset` dengan nama deskriptif dan daftar pernyataan aturan di dalam kurung kurawal `{ ... }`:

```text
ruleset "python_clean_code_standard" {
    use "clean_code";
    use "pep8";

    naming function is snake_case;
    naming class is PascalCase;
    naming variable is snake_case;
    naming constant is UPPER_CASE;
    naming min_length = 3;

    limit max_line_length = 79;
    limit max_function_lines = 20;
    limit max_parameters = 3;
    limit max_nesting = 3;

    forbid magic_numbers;
    forbid bare_except;
}
```

### 3.2 Jenis Pernyataan (*Statements*) yang Direncanakan
1. **`use "<standar>";`**  
   Menentukan standar acuan yang digunakan oleh ruleset (nilai valid: `"clean_code"`, `"pep8"`).
2. **`naming <target> is <style>;` atau `naming min_length = <angka>;`**  
   - `<target>`: `function`, `class`, `variable`, `constant`
   - `<style>`: `snake_case`, `PascalCase`, `camelCase`, `UPPER_CASE`
3. **`limit <metric> = <angka>;`**  
   - `<metric>`: `max_line_length`, `max_function_lines`, `max_parameters`, `max_nesting`
   - `<angka>`: bilangan bulat positif (`> 0`).
4. **`forbid <pattern>;`**  
   - `<pattern>`: `magic_numbers`, `bare_except`, `short_names` (dan dapat dikembangkan sesuai kebutuhan analyzer).

### 3.3 Komentar
Komentar baris tunggal direncanakan menggunakan `# ...` atau `// ...` (akan difinalisasi pada `grammar.lark` di Sesi 2).

---

## 4. Rancangan Validasi Semantik (Persiapan Sesi 3)
Selain validasi sintaks oleh `grammar.lark`, file `.ccdsl` perlu divalidasi secara semantik sebelum analisis kode Python dijalankan:
1. **Duplikasi Aturan (*Duplicate Rules*):**  
   Mencegah pendefinisian aturan yang sama lebih dari satu kali dalam satu `ruleset` (misalnya dua `limit max_parameters` dengan nilai berbeda atau dua `naming function`).
2. **Validasi Nilai Ambang Batas (*Threshold Validation*):**  
   Nilai pada `limit` dan `naming min_length` harus berupa bilangan bulat positif yang masuk akal (misalnya tidak boleh `<= 0`).
3. **Validasi Identifier/Keyword Standar:**  
   Nilai pada `use`, `<target>`, `<style>`, `<metric>`, dan `<pattern>` harus sesuai dengan daftar opsi yang didukung oleh analyzer.

---

## 5. Rencana Alur Kerja & Integrasi Tim
1. **Sesi 1 :** Penyusunan standar acuan, draf spesifikasi di `docs/rancangan-dsl.md`, dan pengisian `README.md` bagian 1–4.
2. **Sesi 2:** Finalisasi `grammar.lark` serta pembuatan `test_cases/rules_valid.ccdsl` dan `test_cases/rules_invalid_syntax.ccdsl`.
3. **Sesi 3:** Implementasi `main.py` (Lark transformer, semantic validator, AST analyzer) dan penambahan `test_cases/rules_invalid_semantic.ccdsl`.
4. **Sesi 4:** Penyiapan `sample_clean.py`, `sample_violations.py`, pencatatan hasil di `test_cases/test_cases.md`, finalisasi `README.md`, dan pengajuan Pull Request.
