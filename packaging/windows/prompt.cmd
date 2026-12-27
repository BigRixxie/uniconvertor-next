@echo off
title UniConvertor Next
set "PATH=%~dp0;%PATH%"
cd /d "%USERPROFILE%"
echo Convert a file:    uniconvertor drawing.svg drawing.pdf
echo All formats:       uniconvertor --help
echo.
cmd /k
