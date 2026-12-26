#!/bin/sh
# Valida lo traducido y vuelca el siguiente lote pendiente
cd /home/claude/tools
python3 bsformat.py build /home/claude/bs/script_ja.json /home/claude/bs/script_es.json /home/claude/bs/es/b*.txt
python3 -c "
import sys,glob; sys.path.insert(0,'/home/claude/tools')
from bsformat import todo
todo('/home/claude/bs/script_ja.json',sorted(glob.glob('/home/claude/bs/es/b*.txt')),${1:-110},'/home/claude/bs/ja/todo.txt')"
