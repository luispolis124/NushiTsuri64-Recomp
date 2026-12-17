from pathlib import Path
import struct
import sys

DEFAULT_ELF = Path("local/nushi64.elf")
DEFAULT_OUT = Path("config/symbols.txt")


def load_elf32_load_segment(elf_path: Path) -> tuple[int, int, bytes]:
    """
    Lê um ELF32 MIPS Big-Endian e retorna (e_entry, p_vaddr, dados_do_segmento).
    """
    data = elf_path.read_bytes()
    if len(data) < 52 or data[:4] != b"\x7fELF":
        raise ValueError("Arquivo não é um ELF32 válido")

    ei_class, ei_data = data[4], data[5]
    if ei_class != 1 or ei_data != 2:
        raise ValueError("Esperado ELF 32-bit Big-Endian (EI_CLASS=1, EI_DATA=2)")

    _, _, _, e_entry, e_phoff, _, _, e_ehsize, e_phentsize, e_phnum, _, _, _ = (
        struct.unpack_from(">16sHHIIIIIHHHHHH", data, 0)
    )

    for idx in range(e_phnum):
        offset = e_phoff + idx * e_phentsize
        p_type, p_offset, p_vaddr, _, p_filesz, _, _, _ = struct.unpack_from(
            ">IIIIIIII", data, offset
        )
        if p_type == 1:  # PT_LOAD
            return e_entry, p_vaddr, data[p_offset : p_offset + p_filesz]

    raise ValueError("Nenhum segmento PT_LOAD encontrado no ELF")


def detect_candidate_functions(code: bytes, base_vaddr: int, max_funcs: int = 250) -> list[int]:
    """
    Heurística simples para detectar possíveis inícios de função MIPS:
    procura 'addiu $sp, $sp, -imm' (0x27BDxxxx com imm negativo) após um 'jr $ra' (0x03E00008).
    """
    candidates: list[int] = []
    jr_ra = 0x03E00008
    saw_jr_ra = False

    for i in range(0, len(code) - 3, 4):
        word = struct.unpack_from(">I", code, i)[0]
        vaddr = base_vaddr + i

        if word == jr_ra:
            saw_jr_ra = True
            continue

        # addiu $sp, $sp, imm -> opcode 0x09 (bits 31..26), rs=29 (0x1D), rt=29 (0x1D)
        if (word >> 26) == 0x09 and ((word >> 21) & 0x1F) == 29 and ((word >> 16) & 0x1F) == 29:
            imm = struct.unpack(">h", struct.pack(">I", word)[2:4])[0]
            if imm < 0 and saw_jr_ra and (vaddr & 0x3) == 0:
                candidates.append(vaddr)
                saw_jr_ra = False
                if len(candidates) >= max_funcs:
                    break

    return candidates


def parse_existing_symbols(symbols_path: Path) -> dict[int, str]:
    """
    Lê linhas no formato 'nome = 0xENDER; [// comentário]' já existentes no arquivo
    para não sobrescrever o que você já renomeou.
    """
    existing: dict[int, str] = {}
    if not symbols_path.exists():
        return existing

    for raw_line in symbols_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.split("//", 1)[0].strip().rstrip(";").strip()
        if "=" not in line:
            continue
        name, addr_str = [part.strip() for part in line.split("=", 1)]
        if not name or not addr_str:
            continue
        try:
            addr = int(addr_str, 0)
            existing[addr] = name
        except ValueError:
            continue

    return existing


def main() -> None:
    elf_path = Path(sys.argv[1]) if len(sys.argv) >= 2 else DEFAULT_ELF
    out_path = Path(sys.argv[2]) if len(sys.argv) >= 3 else DEFAULT_OUT

    entry, base_vaddr, code = load_elf32_load_segment(elf_path)
    existing = parse_existing_symbols(out_path)
    candidates = detect_candidate_functions(code, base_vaddr)

    lines: list[str] = [
        "// Nushi Tsuri 64 (JP) - Symbol Map",
        "// Format: symbol_name = 0xADDRESS;",
        "",
        "// --- Boot / Entrypoint ---",
    ]

    entry_name = existing.get(entry, "entry")
    lines.append(f"{entry_name} = 0x{entry:08X};")
    lines.append("")

    # Mantém quaisquer símbolos já mapeados manualmente (exceto o entry já escrito)
    custom_entries = [
        (addr, name)
        for addr, name in sorted(existing.items())
        if addr != entry and not name.startswith("func_")
    ]
    lines.append("// --- Named / Custom Symbols ---")
    if custom_entries:
        for addr, name in custom_entries:
            lines.append(f"{name} = 0x{addr:08X};")
    else:
        lines.append("// osInitialize = 0x00000000;")
        lines.append("// game_main = 0x00000000;")
    lines.append("")

    lines.append("// --- Auto-detected Candidate Functions (verify in Ghidra/Radare2) ---")
    written_addrs = {entry} | {addr for addr, _ in custom_entries}

    for addr in candidates:
        if addr in written_addrs:
            continue
        name = existing.get(addr, f"func_{addr:08X}")
        lines.append(f"{name} = 0x{addr:08X};")
        written_addrs.add(addr)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text("\n".join(lines) + "\n", encoding="utf-8")

    print(f"ELF entry:           0x{entry:08X}")
    print(f"Custom symbols kept: {len(custom_entries)}")
    print(f"Candidates written:  {len(written_addrs) - 1 - len(custom_entries)}")
    print(f"Updated:             {out_path}")


if __name__ == "__main__":
    main()
