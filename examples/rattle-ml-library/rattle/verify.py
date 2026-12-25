"""第1章と第5章の対照実験を、毎回独立した作業ディレクトリで再現する。"""

from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parent
CAP = "if x > 100 { 100 } else { x }"
KEEP_LIMIT = """    ensures keep { x ≤ 100 → result ≡ x }
    ensures limit { 100 < x → result ≡ 100 }
"""
CHOICE = "ensures choice { specs.Choice left right result }"
WEAK = """ensures choice {
        (result ≤ 1) × (result ≡ 0 → left ≤ right) × (result ≡ 1 → right ≤ left)
    }"""


def variant(project, edits, failures=()):
    with TemporaryDirectory() as tmp:
        dst = Path(tmp) / project
        shutil.copytree(ROOT / project, dst, ignore=shutil.ignore_patterns("target", "*.py", "__pycache__"))
        path = dst / "src/main.rt"
        src = path.read_text(encoding="utf-8")
        for old, new in edits:
            if src.count(old) != 1:
                raise ValueError(f"置換位置を特定できません: {old}")
            src = src.replace(old, new)
        path.write_text(src, encoding="utf-8")

        binary = None
        if project == "contractlab":
            subprocess.run(["cargo-rattle", "build", "--offline", "-j", "3"], cwd=dst, check=True)
            debug = dst / "target/debug"
            exe = debug / project
            binary = (exe if exe.exists() else debug / "bin" / project).read_bytes()

        result = subprocess.run(
            ["cargo-rattle", "prove", "--offline", "-j", "3"], cwd=dst,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
        )
        print(result.stdout)
        errors = [line for line in result.stdout.splitlines() if "has goals that its tactic" in line]
        if failures:
            if result.returncode == 0 or any(msg not in result.stdout for msg in failures):
                raise RuntimeError(f"{project} の診断が想定と異なります")
            if project == "contractlab" and len(errors) != 2:
                raise RuntimeError(f"証明が止まった関数を確認してください: {errors}")
        elif result.returncode != 0 or f"Proved `{project}`" not in result.stdout:
            raise RuntimeError(f"{project} の証明に失敗しました")
        return binary


if __name__ == "__main__":
    if not shutil.which("cargo-rattle"):
        raise SystemExit("cargo-rattle を PATH に追加してください。手順は README.md にあります。")
    variant("mini", [])
    variant("mini", [(CAP, "0"), (KEEP_LIMIT, "")])
    variant("mini", [(CAP, "0")], ["returns-clause-keep", "returns-clause-limit"])
    baseline = variant("contractlab", [])
    weakened = variant("contractlab", [(CHOICE, WEAK)], [
        "error: `assign` has goals", "error: `best_split` has goals",
        "returns-clause-nearest", "returns-clause-selection",
    ])
    if baseline != weakened:
        raise RuntimeError("通常ビルドのバイナリが異なります")
    print("想定どおりの証明結果。通常ビルドの二つのバイナリも一致しました。")
