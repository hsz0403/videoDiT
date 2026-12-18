"""Exploratory held-out motion follow-up after M3. No learning or selection."""

from pathlib import Path

ROOT = Path("motion/followup")
ADDENDUM = "4abffa955437ce45f817d9c66f91fb23bac93635"
CAP = "M2/fix/s16000"
ADAPTER = "8d3217512efdfc84598755031b14bc48c87e6ff1e716e55f4f16dea58dde22f6"
PANELS = {"direct": ("CLEAN", 5), "cap": (CAP, None)}
STATUS = {"direct": "exploratory", "cap": "gate failed, exploratory"}
