import os
import sys
from pathlib import Path


def _find_project_root(start: Path) -> Path:
    """Find the project root for both src-layout and flat package layouts."""
    # Prefer the package layout before scanning ancestors. An unrelated
    # main.py in a parent directory must not become this project's root.
    package_dir = start.parent
    package_config = package_dir / "crew" / "config"
    if package_config.exists():
        if package_dir.parent.name == "src":
            return package_dir.parent.parent
        return package_dir.parent

    for parent in [start, *start.parents]:
        if (parent / "pyproject.toml").exists() or (parent / "main.py").exists():
            return parent

    # start = <project>/[src/]crew_project/core
    if package_dir.parent.name == "src":
        return package_dir.parent.parent
    return package_dir.parent


CORE_DIR = Path(__file__).resolve().parent
PACKAGE_DIR = CORE_DIR.parent
ROOT_DIR = _find_project_root(CORE_DIR)
SRC_DIR = ROOT_DIR / "src" if (ROOT_DIR / "src").is_dir() else ROOT_DIR

# Resolve config beside the installed package first. This supports both:
# <root>/src/crew_project/crew/config and <root>/crew_project/crew/config.
PACKAGE_CONFIG_DIR = PACKAGE_DIR / "crew" / "config"
CONFIG_DIR = (
    PACKAGE_CONFIG_DIR
    if PACKAGE_CONFIG_DIR.exists()
    else SRC_DIR / "crew_project" / "crew" / "config"
)

os.environ["CREWAI_STORAGE_DIR"] = str(ROOT_DIR / ".crewai_storage")
TEMP_DIR = ROOT_DIR / ".temp"
TEMP_DIR.mkdir(exist_ok=True)
os.environ["TEMP"] = str(TEMP_DIR)
os.environ["TMP"] = str(TEMP_DIR)

# Preserve the existing runtime assumption that relative application paths are
# rooted at the project directory.
os.chdir(ROOT_DIR)

for p in dict.fromkeys((str(SRC_DIR), str(ROOT_DIR))):
    if p not in sys.path:
        sys.path.insert(0, p)

OUTPUT_DIR = ROOT_DIR / "data" / "ai-agent-output"
ENV_PATH = ROOT_DIR / ".env"

STEP_FILES = {
    "queries": "step1_suggested_search_queries.json",
    "search": "step2_search_results.json",
    "products": "step3_result_product_details.json",
    "report": "step_4_procurement_report.html",
    "metrics": "step5_metrics.json",
}

REPORT_PATH = OUTPUT_DIR / STEP_FILES["report"]
METRICS_PATH = OUTPUT_DIR / STEP_FILES["metrics"]
LATEST_CONFIG_PATH = OUTPUT_DIR / "latest_config.json"
