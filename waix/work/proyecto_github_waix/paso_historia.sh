#!/bin/sh
mkdir -p ~/waix/work
git -C ~/waix log --all --oneline -- bin/proyectos.py > ~/waix/work/historia_gh.txt
cat ~/waix/work/historia_gh.txt
