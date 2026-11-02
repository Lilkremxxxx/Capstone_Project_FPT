#!/bin/bash
# usage: render.sh <name> ; converts <name>.docx on minipc to pdf with Times fonts, pulls pdf + page images
SP="$1"; N="$2"
ssh minipc 'mkdir -p /tmp/fs_rep1/xdg/fonts'; scp -q /c/Windows/Fonts/times.ttf /c/Windows/Fonts/timesbd.ttf /c/Windows/Fonts/timesi.ttf /c/Windows/Fonts/timesbi.ttf /c/Windows/Fonts/cambria.ttc minipc:/tmp/fs_rep1/xdg/fonts/
scp -q "$SP/$N.docx" minipc:/tmp/fs_rep1/
ssh minipc "cd /tmp/fs_rep1 && rm -f $N.pdf p-*.png && XDG_DATA_HOME=/tmp/fs_rep1/xdg timeout 120 soffice -env:UserInstallation=file:///tmp/fs_rep1/lo --headless --convert-to pdf $N.docx >/dev/null 2>&1; pdfinfo $N.pdf | grep Pages; pdffonts $N.pdf | awk 'NR>2{print \$1}' | sort -u | head; pdftoppm -r 70 -png $N.pdf p"
rm -f "$SP"/render1/*; mkdir -p "$SP/render1"; scp -q "minipc:/tmp/fs_rep1/p-*.png" "$SP/render1/"; scp -q "minipc:/tmp/fs_rep1/$N.pdf" "$SP/"
