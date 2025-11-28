@echo off
setlocal
set ROOT=%~dp0..
set PYTHONPATH=%ROOT%\src
python -m prompt_orchestrator.server %*
