@echo off
REM ==============================================================================
REM Quick 1-Command to Open HTML Reports in Default Browser
REM Usage:
REM   open_report.bat          -> Opens Info-Tech Accounting Master Report
REM   open_report.bat exports  -> Opens Master All-Exports Dashboard
REM ==============================================================================
if /I "%1"=="exports" (
    start "" "%~dp0reports\all_exports_master_report.html"
) else if /I "%1"=="export" (
    start "" "%~dp0reports\all_exports_master_report.html"
) else (
    start "" "%~dp0reports\infotech_master_report_latest.html"
)
