@echo off
REM ==============================================================================
REM Unified 1-Command Runner for All Happie FSM Export Tests
REM Runs all 4 Export suites, verifies 115 columns, compiles consolidated Master
REM All-Exports Dashboard and automatically opens it in your default browser.
REM ==============================================================================
python "%~dp0run_all_exports.py" --open %*


