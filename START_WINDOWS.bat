@echo off
setlocal EnableExtensions
chcp 65001 >nul
title HAPHONG x AEBT - Windows IPA Builder
color 0D
cls
echo.
echo  ==========================================================
echo       HAPHONG x AEBT - WINDOWS IPA BUILDER
echo  ==========================================================
echo.
where gh >nul 2>nul
if errorlevel 1 (
  echo [!] Chua tim thay GitHub CLI (gh).
  echo     Cai tai: https://cli.github.com/
  echo     Sau do dong mo lai cua so nay.
  pause
  exit /b 1
)
gh auth status >nul 2>nul
if errorlevel 1 (
  echo [!] Ban chua dang nhap GitHub CLI.
  echo     Hay chay: gh auth login
  pause
  exit /b 1
)
echo Nhap repository GitHub cua ban theo dang OWNER/REPO.
echo Vi du: ten-tai-khoan/HAPHONG-AEBT
set /p REPO=Repository: 
if "%REPO%"=="" (
  echo [!] Ban chua nhap repository.
  pause
  exit /b 1
)
echo.
echo [1/3] Dang kich hoat build tren macOS runner...
gh workflow run build-ipa.yml --repo "%REPO%" --ref main
if errorlevel 1 (
  echo [!] Khong kich hoat duoc workflow.
  echo     Kiem tra repo da co file .github/workflows/build-ipa.yml
  pause
  exit /b 1
)
echo.
echo [2/3] Dang tim build vua tao...
set RUN_ID=
for /l %%i in (1,1,20) do (
  for /f "delims=" %%R in ('gh run list --repo "%REPO%" --workflow build-ipa.yml --limit 1 --json databaseId --jq ".[0].databaseId" 2^>nul') do set RUN_ID=%%R
  if defined RUN_ID goto FOUND
  timeout /t 3 /nobreak >nul
)
:FOUND
if not defined RUN_ID (
  echo [!] Chua lay duoc ma build. Mo GitHub Actions de kiem tra.
  pause
  exit /b 1
)
echo Build ID: %RUN_ID%
echo.
echo [3/3] Dang cho build va tai IPA ve may...
gh run watch %RUN_ID% --repo "%REPO%" --exit-status
if errorlevel 1 (
  echo [!] Build that bai. Xem log tai tab Actions tren GitHub.
  pause
  exit /b 1
)
if not exist output mkdir output
gh run download %RUN_ID% --repo "%REPO%" --name HAPHONG-IPA --dir output
if errorlevel 1 (
  echo [!] Build xong nhung tai artifact that bai.
  pause
  exit /b 1
)
echo.
echo [OK] File IPA nam trong thu muc output.
explorer output
pause
