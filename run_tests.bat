@echo off
cd /d "%~dp0"
python main.py valid.txt
python main.py error.txt
python main.py complex.txt
pause
