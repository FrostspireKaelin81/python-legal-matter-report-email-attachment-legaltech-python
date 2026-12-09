from pathlib import Path

from src.legal_report import run, sample_matter


result = run(sample_matter(), Path("out/matter-report.pdf"))
print(result)
