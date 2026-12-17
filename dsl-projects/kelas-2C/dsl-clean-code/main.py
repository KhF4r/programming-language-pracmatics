"""
Clean Code Analyzer DSL - Parser, Semantic Validator, and Python Code Checker.

"""

from __future__ import annotations

import ast
import re
import sys
from pathlib import Path
from typing import Any

try:
    from lark import Lark, Transformer, exceptions as lark_exceptions
except ImportError as exc:
    raise SystemExit(
        "Library 'lark' belum terpasang. Jalankan: pip install lark"
    ) from exc


# ---------------------------------------------------------------------------
# 1. Transformer: Mengubah Parse Tree Lark menjadi dictionary terstruktur
# ---------------------------------------------------------------------------

class CleanCodeDSLTransformer(Transformer):
    def start(self, items):
        return items[0]

    def ruleset(self, items):
        name = items[0][1:-1]  # hapus tanda kutip
        rules = items[1:]
        return {"name": name, "rules": rules}

    def rule(self, items):
        return items[0]

    def rule_enabled(self, items):
        return {
            "type": "enabled",
            "rule": str(items[0]),
            "severity": str(items[1]),
        }

    def rule_naming(self, items):
        target = str(items[0])
        style = str(items[1])
        severity = str(items[2]) if len(items) > 2 and items[2] is not None else "warning"
        return {
            "type": "naming",
            "target": target,
            "style": style,
            "severity": severity,
        }

    def rule_limit(self, items):
        metric = str(items[0])
        value = int(items[1])
        severity = str(items[2]) if len(items) > 2 and items[2] is not None else "warning"
        bound = "min" if metric == "name_length" else "max"
        return {
            "type": "limit",
            "metric": metric,
            "bound": bound,
            "value": value,
            "severity": severity,
        }

    def rule_flag(self, items):
        item = str(items[0])
        severity = str(items[1]) if len(items) > 1 and items[1] is not None else "warning"
        return {
            "type": "flag",
            "item": item,
            "severity": severity,
        }


# ---------------------------------------------------------------------------
# 2. Semantic Analysis untuk file DSL
# ---------------------------------------------------------------------------

def validate_ruleset_semantics(ruleset: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    if not ruleset["name"].strip():
        errors.append("Nama ruleset tidak boleh kosong.")

    seen_naming: set[str] = set()
    seen_limit: set[str] = set()
    seen_flag: set[str] = set()
    seen_enabled: set[str] = set()

    for rule in ruleset["rules"]:
        rtype = rule["type"]

        if rtype == "enabled":
            key = rule["rule"]
            if key in seen_enabled:
                errors.append(f"Duplikasi aturan 'use {key}'.")
            seen_enabled.add(key)

        elif rtype == "naming":
            key = rule["target"]
            if key in seen_naming:
                errors.append(f"Duplikasi aturan naming untuk target '{key}'.")
            seen_naming.add(key)

        elif rtype == "limit":
            key = rule["metric"]
            val = rule["value"]
            if key in seen_limit:
                errors.append(f"Duplikasi aturan limit untuk metrik '{key}'.")
            seen_limit.add(key)

            if val <= 0:
                errors.append(
                    f"Nilai limit untuk '{key}' harus lebih besar dari 0 (ditemukan {val})."
                )
            if key == "line_length" and val < 20:
                errors.append(
                    f"Limit 'line_length' ({val}) terlalu kecil; minimal yang wajar adalah 20."
                )

        elif rtype == "flag":
            key = rule["item"]
            if key in seen_flag:
                errors.append(f"Duplikasi aturan forbid untuk '{key}'.")
            seen_flag.add(key)

    return errors


# ---------------------------------------------------------------------------
# 3. Helper Konvensi Penamaan & Kedalaman Nesting
# ---------------------------------------------------------------------------

NAMING_PATTERNS = {
    "snake_case": re.compile(r"^_?[a-z][a-z0-9_]*$"),
    "PascalCase": re.compile(r"^_?[A-Z][a-zA-Z0-9]*$"),
    "UPPER_SNAKE_CASE": re.compile(r"^[A-Z][A-Z0-9_]*$"),
    "camelCase": re.compile(r"^_?[a-z][a-zA-Z0-9]*$"),
}

LOOP_VARS_ALLOWED = {"i", "j", "k", "x", "y", "n", "_"}


def matches_naming(name: str, style: str) -> bool:
    if name.startswith("__") and name.endswith("__"):
        return True  # dunder method Python
    pattern = NAMING_PATTERNS.get(style)
    return bool(pattern and pattern.match(name))


def compute_max_nesting(node: ast.AST, current: int = 0) -> int:
    nesting_types = (ast.If, ast.For, ast.AsyncFor, ast.While, ast.With, ast.AsyncWith, ast.Try)
    best = current
    for child in ast.iter_child_nodes(node):
        next_depth = current + 1 if isinstance(child, nesting_types) else current
        best = max(best, compute_max_nesting(child, next_depth))
    return best


# ---------------------------------------------------------------------------
# 4. Analyzer Kode Python Berdasarkan Ruleset DSL
# ---------------------------------------------------------------------------

def analyze_python_file(target_path: Path, ruleset: dict[str, Any]) -> list[dict[str, Any]]:
    source = target_path.read_text(encoding="utf-8")
    lines = source.splitlines()
    tree = ast.parse(source, filename=str(target_path))

    naming_rules = {r["target"]: r for r in ruleset["rules"] if r["type"] == "naming"}
    limit_rules = {r["metric"]: r for r in ruleset["rules"] if r["type"] == "limit"}
    flag_rules = {r["item"]: r for r in ruleset["rules"] if r["type"] == "flag"}

    findings: list[dict[str, Any]] = []

    def add_finding(severity: str, line: int, rule_name: str, message: str):
        findings.append(
            {
                "severity": severity,
                "line": line,
                "rule": rule_name,
                "message": message,
            }
        )

    # A. Cek panjang baris (line_length)
    if "line_length" in limit_rules:
        r = limit_rules["line_length"]
        max_len = r["value"]
        for idx, line in enumerate(lines, start=1):
            if len(line) > max_len:
                add_finding(
                    r["severity"],
                    idx,
                    "limit:line_length",
                    f"Panjang baris {len(line)} karakter melebihi batas {max_len}.",
                )

    # B. Cek AST untuk class, function, variable, constant, nesting, except, magic_number
    for node in ast.walk(tree):
        # Class
        if isinstance(node, ast.ClassDef):
            if "class" in naming_rules:
                r = naming_rules["class"]
                if not matches_naming(node.name, r["style"]):
                    add_finding(
                        r["severity"],
                        node.lineno,
                        "naming:class",
                        f"Class '{node.name}' tidak sesuai gaya {r['style']}.",
                    )

        # Function / Method
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            if "function" in naming_rules:
                r = naming_rules["function"]
                if not matches_naming(node.name, r["style"]):
                    add_finding(
                        r["severity"],
                        node.lineno,
                        "naming:function",
                        f"Fungsi '{node.name}' tidak sesuai gaya {r['style']}.",
                    )

            if "name_length" in limit_rules and not (node.name.startswith("__") and node.name.endswith("__")):
                r = limit_rules["name_length"]
                if len(node.name) < r["value"]:
                    add_finding(
                        r["severity"],
                        node.lineno,
                        "limit:name_length",
                        f"Nama fungsi '{node.name}' terlalu pendek ({len(node.name)} < {r['value']}).",
                    )

            if "function_lines" in limit_rules:
                r = limit_rules["function_lines"]
                end_lineno = getattr(node, "end_lineno", node.lineno)
                length = end_lineno - node.lineno + 1
                if length > r["value"]:
                    add_finding(
                        r["severity"],
                        node.lineno,
                        "limit:function_lines",
                        f"Fungsi '{node.name}' memiliki {length} baris (maks {r['value']}).",
                    )

            if "function_params" in limit_rules:
                r = limit_rules["function_params"]
                args = [a.arg for a in node.args.args if a.arg not in ("self", "cls")]
                if len(args) > r["value"]:
                    add_finding(
                        r["severity"],
                        node.lineno,
                        "limit:function_params",
                        f"Fungsi '{node.name}' memiliki {len(args)} parameter (maks {r['value']}).",
                    )

            if "nesting_depth" in limit_rules:
                r = limit_rules["nesting_depth"]
                depth = compute_max_nesting(node)
                if depth > r["value"]:
                    add_finding(
                        r["severity"],
                        node.lineno,
                        "limit:nesting_depth",
                        f"Kedalaman nesting fungsi '{node.name}' adalah {depth} (maks {r['value']}).",
                    )

        # Assignment (variable vs constant di level modul)
        elif isinstance(node, ast.Assign):
            for target in node.targets:
                if isinstance(target, ast.Name):
                    var_name = target.id
                    is_upper = var_name.isupper() and len(var_name) > 1

                    if is_upper and "constant" in naming_rules:
                        r = naming_rules["constant"]
                        if not matches_naming(var_name, r["style"]):
                            add_finding(
                                r["severity"],
                                node.lineno,
                                "naming:constant",
                                f"Konstanta '{var_name}' tidak sesuai gaya {r['style']}.",
                            )
                    elif not is_upper and "variable" in naming_rules:
                        r = naming_rules["variable"]
                        if not matches_naming(var_name, r["style"]):
                            add_finding(
                                r["severity"],
                                node.lineno,
                                "naming:variable",
                                f"Variabel '{var_name}' tidak sesuai gaya {r['style']}.",
                            )

                    if "single_char_name" in flag_rules and len(var_name) == 1 and var_name not in LOOP_VARS_ALLOWED:
                        r = flag_rules["single_char_name"]
                        add_finding(
                            r["severity"],
                            node.lineno,
                            "forbid:single_char_name",
                            f"Nama variabel 1 karakter '{var_name}' kurang deskriptif.",
                        )

                    if "name_length" in limit_rules and var_name not in LOOP_VARS_ALLOWED:
                        r = limit_rules["name_length"]
                        if len(var_name) < r["value"]:
                            add_finding(
                                r["severity"],
                                node.lineno,
                                "limit:name_length",
                                f"Nama variabel '{var_name}' terlalu pendek ({len(var_name)} < {r['value']}).",
                            )

        # Empty except block
        elif isinstance(node, ast.ExceptHandler):
            if "empty_except" in flag_rules:
                if len(node.body) == 1 and isinstance(node.body[0], ast.Pass):
                    r = flag_rules["empty_except"]
                    add_finding(
                        r["severity"],
                        node.lineno,
                        "forbid:empty_except",
                        "Blok 'except' hanya berisi 'pass' (swallow exception).",
                    )

        # Magic numbers (angka literal selain 0, 1, -1 di luar assignment konstanta)
        elif isinstance(node, ast.Compare) and "magic_number" in flag_rules:
            for comp in node.comparators:
                if isinstance(comp, ast.Constant) and isinstance(comp.value, (int, float)) and not isinstance(comp.value, bool):
                    if comp.value not in (0, 1, -1):
                        r = flag_rules["magic_number"]
                        add_finding(
                            r["severity"],
                            node.lineno,
                            "forbid:magic_number",
                            f"Magic number '{comp.value}' ditemukan dalam perbandingan; pertimbangkan gunakan konstanta.",
                        )

    findings.sort(key=lambda f: (f["line"], f["severity"]))
    return findings


# ---------------------------------------------------------------------------
# 5. Entry Point CLI
# ---------------------------------------------------------------------------

def load_parser() -> Lark:
    grammar_path = Path(__file__).parent / "grammar.lark"
    return Lark(grammar_path.read_text(encoding="utf-8"), start="start", parser="lalr")


def parse_dsl_file(dsl_path: Path) -> dict[str, Any]:
    parser = load_parser()
    text = dsl_path.read_text(encoding="utf-8")
    tree = parser.parse(text)
    return CleanCodeDSLTransformer().transform(tree)


def main() -> None:
    if len(sys.argv) < 2:
        print("Penggunaan: python main.py <file_rules.ccdsl> [target_code.py]")
        sys.exit(1)

    dsl_path = Path(sys.argv[1])
    if not dsl_path.exists():
        print(f"[ERROR] File DSL tidak ditemukan: {dsl_path}")
        sys.exit(1)

    try:
        ruleset = parse_dsl_file(dsl_path)
    except lark_exceptions.LarkError as err:
        print(f"[SYNTAX ERROR] Gagal mem-parsing {dsl_path.name}:")
        print(err)
        sys.exit(1)

    sem_errors = validate_ruleset_semantics(ruleset)
    if sem_errors:
        print(f"[SEMANTIC ERROR] Ruleset '{ruleset['name']}' tidak valid:")
        for e in sem_errors:
            print(f"  - {e}")
        sys.exit(1)

    print(f"[OK] Ruleset '{ruleset['name']}' valid ({len(ruleset['rules'])} aturan).")

    if len(sys.argv) < 3:
        return

    target_path = Path(sys.argv[2])
    if not target_path.exists():
        print(f"[ERROR] File target tidak ditemukan: {target_path}")
        sys.exit(1)

    findings = analyze_python_file(target_path, ruleset)
    print(f"\nHasil Analisis untuk {target_path.name}:")
    if not findings:
        print("  Tidak ada pelanggaran Clean Code ditemukan.")
        return

    counts = {"error": 0, "warning": 0, "info": 0}
    for f in findings:
        counts[f["severity"]] = counts.get(f["severity"], 0) + 1
        print(
            f"  [{f['severity'].upper()}] Baris {f['line']} ({f['rule']}): {f['message']}"
        )

    print(
        f"\nRingkasan: {counts['error']} error, {counts['warning']} warning, {counts['info']} info."
    )


if __name__ == "__main__":
    main()
