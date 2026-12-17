# NushiTsuri64-Recomp

Static recompilation project for **Nushi Tsuri 64** (*ぬし釣り64*), developed using [N64Recomp](https://github.com/N64Recomp/N64Recomp).

This project aims to statically recompile the original Nintendo 64 game binary into C code, allowing it to be compiled and run natively on modern platforms with improved performance, modern controller support, and potential quality-of-life enhancements.

---

## About the Game

* **English Title:** Nushi Tsuri 64
* **Japanese Title:** ぬし釣り64 (*Nushi Tsuri 64: Shiokaze ni Notte* / *Legend of the River King* series)
* **Platform:** Nintendo 64 (N64)
* **Region:** Japan (NTSC-J)
* **Genre:** Fishing / RPG

---

## Supported ROM Version

To build this project, you must provide your own legally obtained copy of the game in `.z64` or `.n64` (big-endian) format. Currently, only the following ROM version is supported:

| Region | Format | File Name (Expected) | SHA-1 Hash |
| :--- | :--- | :--- | :--- |
| Japan (NTSC-J) | `.z64` / `.n64` (Big-Endian) | `nushitsuri64.z64` or `nushitsuri64.n64` | `INSERIR_HASH_SHA1_DA_ROM_AQUI` |

> **Note on `.n64` vs `.z64`:** Make sure your ROM file is in **big-endian** byte order (the native N64 format). While some `.n64` dumps are already big-endian, others use little-endian byte ordering—if your SHA-1 hash doesn't match, convert it to `.z64` (big-endian) first.

> **How to verify your ROM's SHA-1 hash:**
> * **Linux / macOS:** Run `sha1sum nushitsuri64.z64` (or `sha1sum nushitsuri64.n64` / `shasum -a 1 <file>`) in your terminal.
> * **Windows (PowerShell):** Run `Get-FileHash nushitsuri64.z64 -Algorithm SHA1` (or replace with `nushitsuri64.n64`).

---

## How to Build

### Prerequisites

Make sure you have the following tools installed on your system:
* [Git](https://git-scm.com/)
* [CMake](https://cmake.org/) (3.20 or newer)
* A C/C++ compiler (GCC, Clang, or MSVC)
* [N64Recomp](https://github.com/N64Recomp/N64Recomp) (and its submodule dependencies, if applicable)
* Python 3 (if required by helper scripts)

### Step-by-Step Instructions

1. **Clone the repository:**
   ```bash
   git clone --recursive [https://github.com/luispolis124/NushiTsuri64-Recomp.git](https://github.com/luispolis124/NushiTsuri64-Recomp.git)
   cd NushiTsuri64-Recomp

 * Place your ROM:
   Copy your legally obtained ROM (.z64 or .n64) to the root of the repository (or the designated folder) and ensure it matches the expected filename and SHA-1 hash listed above.
 * Run the recompilation tool:
   Use N64Recomp with the repository's configuration file (.toml) to generate the recompiled C source files:
   ./N64Recomp <nome-do-arquivo-de-config>.toml

 * Configure and compile with CMake:
   cmake -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build --parallel

 * Run the executable:
   The compiled binary will be located inside the build/ directory.
Project Structure
 * syms/ — Symbol maps and function annotations for the game binary.
 * *.toml — Configuration files for N64Recomp.
 * scripts/ — Helper build scripts and tooling.
Legal / Copyright Notice
This repository contains only original configuration files, symbol maps, and build scripts. No proprietary game assets, ROMs, or copyrighted binaries are included or distributed. You must provide your own legally obtained copy of the game locally.
License
This project is licensed under the GNU General Public License v3.0 - see the LICENSE file for details.
