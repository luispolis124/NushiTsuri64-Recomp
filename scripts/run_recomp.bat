@echo off
set RECOMP_EXE=C:\Users\luisf\N64Recomp\build\N64Recomp.exe
if not exist "local\nushi64.elf" (
    echo [ERRO] Coloque o arquivo local\nushi64.elf antes de rodar.
    exit /b 1
)
"%%RECOMP_EXE%%" config\nushi64.toml
