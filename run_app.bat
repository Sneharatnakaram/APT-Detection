@echo off
echo =====================================
echo   APT ANOMALY DETECTION SYSTEM
echo =====================================

echo [1/2] Running detection...
python artifact_if.py

echo.
echo [2/2] Launching dashboard...
streamlit run dashboard.py

pause
