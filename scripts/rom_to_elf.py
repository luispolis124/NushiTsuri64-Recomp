from pathlib import Path
import struct
import sys

# Reaproveita a normalização de scripts/inspect_n64.py
from inspect_n64 import normalise_rom

DEFAULT_OUTPUT = Path("local/nushi64.elf")
DEFAULT_ROM_OFFSET = 0x1000  # Início típico do código de boot após o header + IPL3


def build_elf32_mips_be(code: bytes, entry_vaddr: int) -> bytes:
    """
    Gera um arquivo ELF32 MIPS Big-Endian mínimo contendo uma seção .text
    carregada em entry_vaddr.
    """
    ehdr_size = 52
    phdr_size = 32
    shdr_size = 40

    # Tabela de strings das seções (.shstrtab)
    shstrtab = b"\x00.text\x00.shstrtab\x00"
    text_offset = ehdr_size + phdr_size
    shstrtab_offset = text_offset + len(code)

    # Alinha a tabela de cabeçalhos de seção em 4 bytes
    shdr_pad = (4 - ((shstrtab_offset + len(shstrtab)) % 4)) % 4
    shoff = shstrtab_offset + len(shstrtab) + shdr_pad

    # e_ident (16 bytes): ELF magic, 32-bit, big-endian, version 1
    e_ident = b"\x7fELF" + bytes([1, 2, 1, 0]) + b"\x00" * 8

    # Cabeçalho ELF32 (big-endian)
    ehdr = struct.pack(
        ">16sHHIIIIIHHHHHH",
        e_ident,
        2,              # e_type: ET_EXEC
        8,              # e_machine: EM_MIPS
        1,              # e_version: EV_CURRENT
        entry_vaddr,    # e_entry
        ehdr_size,      # e_phoff
        shoff,          # e_shoff
        0x20000000,     # e_flags: EF_MIPS_ARCH_3 (comum no N64)
        ehdr_size,      # e_ehsize
        phdr_size,      # e_phentsize
        1,              # e_phnum (1 PT_LOAD)
        shdr_size,      # e_shentsize
        3,              # e_shnum (NULL, .text, .shstrtab)
        2,              # e_shstrndx
    )

    # Program Header (PT_LOAD)
    phdr = struct.pack(
        ">IIIIIIII",
        1,              # p_type: PT_LOAD
        text_offset,    # p_offset
        entry_vaddr,    # p_vaddr
        entry_vaddr,    # p_paddr
        len(code),      # p_filesz
        len(code),      # p_memsz
        7,              # p_flags: R | W | X
        0x1000,         # p_align
    )

    # Section Headers: NULL, .text, .shstrtab
    shdr_null = b"\x00" * shdr_size
    shdr_text = struct.pack(
        ">IIIIIIIIII",
        1,              # sh_name: ".text"
        1,              # sh_type: SHT_PROGBITS
        0x6,            # sh_flags: SHF_ALLOC | SHF_EXECINSTR
        entry_vaddr,    # sh_addr
        text_offset,    # sh_offset
        len(code),      # sh_size
        0,              # sh_link
        0,              # sh_info
        4,              # sh_addralign
        0,              # sh_entsize
    )
    shdr_shstr = struct.pack(
        ">IIIIIIIIII",
        7,                  # sh_name: ".shstrtab"
        3,                  # sh_type: SHT_STRTAB
        0,                  # sh_flags
        0,                  # sh_addr
        shstrtab_offset,    # sh_offset
        len(shstrtab),      # sh_size
        0,                  # sh_link
        0,                  # sh_info
        1,                  # sh_addralign
        0,                  # sh_entsize
    )

    return (
        ehdr
        + phdr
        + code
        + shstrtab
        + (b"\x00" * shdr_pad)
        + shdr_null
        + shdr_text
        + shdr_shstr
    )


def main() -> None:
    if len(sys.argv) < 2 or len(sys.argv) > 3:
        raise SystemExit(
            "Usage: python3 scripts/rom_to_elf.py <ROM> [output.elf]"
        )

    rom_path = Path(sys.argv[1])
    out_path = Path(sys.argv[2]) if len(sys.argv) == 3 else DEFAULT_OUTPUT

    raw = rom_path.read_bytes()
    rom, order = normalise_rom(raw)

    entry = struct.unpack_from(">I", rom, 0x08)[0]
    code = rom[DEFAULT_ROM_OFFSET:]

    elf_bytes = build_elf32_mips_be(code, entry)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_bytes(elf_bytes)

    print(f"Input order:  {order}")
    print(f"Entry point:  {entry:#010x}")
    print(f"Code size:    {len(code):#x} bytes")
    print(f"Wrote ELF to: {out_path}")


if __name__ == "__main__":
    main()
