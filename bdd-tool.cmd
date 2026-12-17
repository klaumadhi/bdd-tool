@echo off
rem Starts bdd-tool.py with the tool's own Python (it has the Gherkin parser and Behave).
rem In PowerShell, in this folder:   .\bdd-tool Projects\demo_shop
rem From any folder:                 & "C:\Users\PC\Desktop\bdd-tool-current\bdd-tool.cmd" C:\gh\apps\snap
"C:\gh\venv_ir\Scripts\python.exe" "%~dp0bdd-tool.py" %*
