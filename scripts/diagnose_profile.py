#!/usr/bin/env python3
import sys
from pathlib import Path as _Path
sys.path.insert(0, str(_Path(__file__).resolve().parents[1]))
from operator_kb.cli import diagnose_main
raise SystemExit(diagnose_main())
