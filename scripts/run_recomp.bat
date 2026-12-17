@echo off
setlocal

set "RECOMP_EXE=C:\Users\luisf\N64Recomp\build\N64Recomp.exe"
set "ELF_FILE=local\nushi64.elf"
set "TOML_FILE=config\nushi64.toml"

if not exist "%TOML_FILE%" if exist "nushi64.toml" (
    set "TOML_FILE=nushi64.toml"
)

if not exist "%RECOMP_EXE%" (
    echo [ERRO] N64Recomp.exe nao encontrado em: "%RECOMP_EXE%"
    exit /b 1
)

if not exist "%ELF_FILE%" (
    echo [ERRO] Coloque o arquivo %ELF_FILE% antes de rodar.
    exit /b 1
)

if not exist "%TOML_FILE%" (
    echo [ERRO] Arquivo de configuracao nao encontrado: %TOML_FILE%
    exit /b 1
)

if not exist "recomp_out\funcs" (
    mkdir "recomp_out\funcs"
)

"%RECOMP_EXE%" "%TOML_FILE%"
if errorlevel 1 (
    echo [ERRO] Falha durante a execucao do N64Recomp.
    exit /b %ERRORLEVEL%
)

echo [OK] Recompilacao concluida. Saida em recomp_out\funcs
exit /b 0
