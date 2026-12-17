from pathlib import Path
import argparse
import shutil
import subprocess
import sys

ROOT_DIR = Path(__file__).resolve().parent.parent
DEFAULT_ELF = ROOT_DIR / "local/nushi64.elf"
DEFAULT_SYMBOLS = ROOT_DIR / "config/symbols.txt"
DEFAULT_CONFIG = ROOT_DIR / "nushi64.toml"
DEFAULT_OUT_FUNCS = ROOT_DIR / "recomp_out/funcs"
DEFAULT_BUILD_DIR = ROOT_DIR / "build"


def find_n64recomp(explicit_bin: str | None) -> Path | None:
    if explicit_bin:
        candidate = Path(explicit_bin)
        return candidate if candidate.exists() else None

    from_path = shutil.which("N64Recomp") or shutil.which("n64recomp")
    if from_path:
        return Path(from_path)

    local_candidates = [
        ROOT_DIR / "N64Recomp",
        ROOT_DIR / "N64Recomp.exe",
        ROOT_DIR / "tools/N64Recomp",
        ROOT_DIR / "tools/N64Recomp.exe",
    ]
    for candidate in local_candidates:
        if candidate.exists():
            return candidate
    return None


def run_cmd(cmd: list[str], cwd: Path) -> None:
    print(f"+ {' '.join(cmd)}")
    subprocess.run(cmd, cwd=cwd, check=True)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Valida entradas e executa N64Recomp + CMake para o NushiTsuri64-Recomp."
    )
    parser.add_argument("--elf", default=str(DEFAULT_ELF), help="Caminho para local/nushi64.elf")
    parser.add_argument("--symbols", default=str(DEFAULT_SYMBOLS), help="Caminho para config/symbols.txt")
    parser.add_argument("--config", default=str(DEFAULT_CONFIG), help="Caminho para nushi64.toml")
    parser.add_argument("--recomp-bin", default=None, help="Caminho explícito para o executável N64Recomp")
    parser.add_argument("--build-dir", default=str(DEFAULT_BUILD_DIR), help="Diretório de build do CMake")
    parser.add_argument("--skip-cmake", action="store_true", help="Roda apenas a etapa do N64Recomp")
    args = parser.parse_args()

    elf_path = Path(args.elf)
    symbols_path = Path(args.symbols)
    config_path = Path(args.config)
    build_dir = Path(args.build_dir)

    missing = [str(p) for p in (elf_path, symbols_path, config_path) if not p.exists()]
    if missing:
        raise SystemExit(
            "Arquivos necessários não encontrados:\n  - " + "\n  - ".join(missing)
        )

    DEFAULT_OUT_FUNCS.mkdir(parents=True, exist_ok=True)

    recomp_bin = find_n64recomp(args.recomp_bin)
    if recomp_bin is None:
        raise SystemExit(
            "Executável N64Recomp não encontrado no PATH nem em caminhos locais. "
            "Passe --recomp-bin /caminho/para/N64Recomp ou instale-o primeiro."
        )

    run_cmd([str(recomp_bin), str(config_path)], cwd=ROOT_DIR)

    if args.skip_cmake:
        print("Etapa do CMake ignorada (--skip-cmake).")
        return

    cmake_lists = ROOT_DIR / "CMakeLists.txt"
    if not cmake_lists.exists():
        print(
            "N64Recomp concluído, mas CMakeLists.txt ainda não existe na raiz. "
            "Rode novamente após criar o CMakeLists.txt ou use --skip-cmake por enquanto."
        )
        return

    cmake_bin = shutil.which("cmake")
    if not cmake_bin:
        raise SystemExit("cmake não encontrado no PATH.")

    run_cmd([cmake_bin, "-B", str(build_dir), "-DCMAKE_BUILD_TYPE=Release"], cwd=ROOT_DIR)
    run_cmd([cmake_bin, "--build", str(build_dir), "--parallel"], cwd=ROOT_DIR)
    print(f"Build concluído em: {build_dir}")


if __name__ == "__main__":
    try:
        main()
    except subprocess.CalledProcessError as exc:
        raise SystemExit(f"Falha ao executar comando (código {exc.returncode}).")
