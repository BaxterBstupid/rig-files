@echo off
title RS READY v1.3
echo RS READY v1.3: the new hard test. It reads the matched photos and RealityScan's second pass.
echo The old RS READY and its results are not touched: this one writes to C:\rig\rs\rs_ready_v1_3
set /p ID=Recording number (for example 125927): 
call C:\Users\Shadow\anaconda3\Scripts\activate.bat rigstation
python C:\rig\rs\tools\ready_v1_3\rs_ready.py %ID% --out C:\rig\rs\rs_ready_v1_3\%ID%
echo.
pause
