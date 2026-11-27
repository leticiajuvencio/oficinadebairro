@echo off
cd /d "%~dp0"
for %%P in (servico_voluntarios servico_objetos servico_ordens servico_laudos) do start "%%P" /D "%%P" "..\.venv\Scripts\python.exe" app.py
