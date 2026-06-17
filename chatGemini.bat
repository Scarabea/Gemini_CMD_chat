@echo off
cls
echo =======================================
echo     VALITSE GEMINI CHATIN TILA (Flash)
echo =======================================
echo  1. Tiivis apuri (Yleinen lyhyt ja suora tyyli)
echo  2. Fokus-valmentaja (Keskittyminen ja askelten pilkkominen)
echo  3. Kommunikointi-sparraaja (Viestien hionta ja roolipeli)
echo  4. Sokraattinen peili (Mielen ja ajatusten jasentely)
echo =======================================
echo.

set /p valinta="Valitse numero (1-4): "

if "%valinta%"=="1" python "C:\Users\heikkal\Desktop\Gemini\Chat_CMD\chat.py" tiivis
if "%valinta%"=="2" python "C:\Users\heikkal\Desktop\Gemini\Chat_CMD\chat.py" fokus
if "%valinta%"=="3" python "C:\Users\heikkal\Desktop\Gemini\Chat_CMD\chat.py" kommunikointi
if "%valinta%"=="4" python "C:\Users\heikkal\Desktop\Gemini\Chat_CMD\chat.py" peili

pause