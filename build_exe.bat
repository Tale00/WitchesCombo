@echo off
chcp 65001 >nul
rem ============================================================
rem  위치스 콤보! 실행 파일(.exe) 만들기
rem  사용법: 게임 .py 파일을 이 파일 위로 끌어다 놓으세요.
rem ============================================================
if "%~1"=="" (
  echo 게임 .py 파일을 이 build_exe.bat 파일 위로 끌어다 놓으세요.
  pause
  exit /b
)
cd /d "%~dp1"

echo [1/3] 필요한 도구를 설치하는 중... (처음 한 번은 몇 분 걸려요)
python -m pip install --upgrade pyinstaller pygame pillow
if errorlevel 1 (
  echo.
  echo 파이썬을 찾지 못했거나 설치에 실패했어요. 위의 메시지를 캡처해서 보여 주세요.
  pause
  exit /b
)

echo [2/3] 실행 파일을 만드는 중...
python -m PyInstaller --onefile --noconsole --noconfirm --name WitchesCombo --hidden-import PIL._tkinter_finder "%~nx1"
if errorlevel 1 (
  echo.
  echo 실행 파일을 만들지 못했어요. 위의 메시지를 캡처해서 보여 주세요.
  pause
  exit /b
)

echo [3/3] 사진, 소리, 글꼴을 dist 폴더로 복사하는 중...
if exist faces  xcopy faces  dist\faces\  /E /I /Y >nul
if exist sounds xcopy sounds dist\sounds\ /E /I /Y >nul
if exist fonts  xcopy fonts  dist\fonts\  /E /I /Y >nul
for %%f in (title.png title.jpg title.jpeg title.webp title_bg.png dice_*.png bgm.ogg bgm.mp3 *.wav *.ttf *.otf) do (
  if exist "%%f" copy /Y "%%f" dist\ >nul
)

echo.
echo 완료! 열린 dist 폴더를 통째로 가져가서 WitchesCombo.exe 를 실행하면 돼요.
explorer dist
pause
