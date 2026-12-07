@echo off
title RS READY
echo RS READY: the hard test every sample goes through.
set /p ID=Sample number (for example 125927): 
call C:\Users\Shadow\anaconda3\Scripts\activate.bat rigstation
python C:\rig\rs\tools\rs_ready.py %ID%
echo.
pause
