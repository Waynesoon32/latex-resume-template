@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo ============================================
echo  Build Resume (LaTeX + Python + Markdown)
echo ============================================
echo.
python build_resume.py
if errorlevel 1 (
  echo.
  echo [FAILED] Build error. Please check messages above.
  pause
  exit /b 1
)
echo.
echo [OK] Resume generated: resume-main.pdf
echo.
pause
