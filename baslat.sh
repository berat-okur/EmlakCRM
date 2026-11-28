#!/bin/bash
# Betigin bulundugu klasore gec; proje hangi klasore kopyalanirsa kopyalansin calisir.
cd "$(dirname "$(readlink -f "$0")")" || exit 1
source venv/bin/activate
python3 app.py
