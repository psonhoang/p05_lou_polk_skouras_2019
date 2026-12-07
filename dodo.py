"""PyDoit pipeline for the Tug of War replication, update and extension.

Run everything with ``doit``; list tasks with ``doit list``. Every task
declares its input files (``file_dep``) and outputs (``targets``); tasks
whose behaviour depends on committed settings also declare
``uptodate=[config_changed(...)]``. Changing END_DATE in src/settings.py
therefore re-runs the pulls (the END_DATE year is refreshed), and every
downstream task re-runs because its input files change.

Layers:  pull_*  ->  clean_* / build_characteristics  ->  exhibits (paper,
full, post windows)  ->  extension / validation / replication checks  ->
report stats  ->  LaTeX report, notebook, ChartBook site  ->  tests.
"""

import sys

sys.path.insert(1, "./src/")

import shutil
import subprocess
from os import environ
from pathlib import Path

import tomllib
from doit.tools import config_changed

from settings import ANALYSIS_DATES, METHOD_PARAMS, config

DOIT_CONFIG = {"backend": "sqlite3", "dep_file": "./.doit-db.sqlite"}

DATA_DIR = config("DATA_DIR")
MANUAL_DATA_DIR = config("MANUAL_DATA_DIR")
OUTPUT_DIR = config("OUTPUT_DIR")
OS_TYPE = config("OS_TYPE")
RESULTS = OUTPUT_DIR / "results"
TABLES = OUTPUT_DIR / "tables"
FIGURES = OUTPUT_DIR / "figures"
WINDOWS = ("paper", "full", "post")
FULL_LEGACY_TAQ = config("TAQ_START_DATE") <= config("START_DATE")
environ["PYDEVD_DISABLE_FILE_VALIDATION"] = "1"


def src(*names):
    """Paths of source files under ./src."""
    return [Path("./src") / n for n in names]


def settings_signature(*keys):
    """Stringified committed settings, for config_changed()."""
    allp = {**ANALYSIS_DATES, **METHOD_PARAMS}
    return {k: str(allp[k]) for k in keys}


START, END = ANALYSIS_DATES["PULL_START_DATE"].year, ANALYSIS_DATES["END_DATE"].year
CRSP_DAILY = [DATA_DIR / "crsp_daily" / f"crsp_daily_{y}.parquet" for y in range(START, END + 1)]
COMPONENTS = [
    DATA_DIR / "crsp_daily_components" / f"components_{y}.parquet" for y in range(START, END + 1)
]
MONTHLY_PANEL = DATA_DIR / "crsp_monthly_panel.parquet"
CHARS = DATA_DIR / "characteristics.parquet"
FRENCH = [
    DATA_DIR / f"french_{n}.parquet"
    for n in ("ff3_monthly", "ff3_daily", "umd_daily", "me_deciles", "mom_deciles", "bm_deciles")
]
CORE_LIB = src(
    "settings.py",
    "exhibit_common.py",
    "portfolios.py",
    "econometrics.py",
    "latex_tables.py",
    "plots.py",
)


# ------------------------------------------------------------------ setup / pulls
def task_config():
    """Create the data and output directories."""
    return {
        "actions": ["python ./src/settings.py"],
        "targets": [DATA_DIR, OUTPUT_DIR],
        "file_dep": ["./src/settings.py"],
        "clean": [],
    }


def task_inspect_wrds():
    """Inspect WRDS schemas and sample rows before large pulls (needs .env)."""
    return {
        "actions": ["python ./src/inspect_wrds_schemas.py"],
        "file_dep": src("inspect_wrds_schemas.py", "wrds_sources.py"),
        "targets": [OUTPUT_DIR / "wrds_schema_report.md"],
        "task_dep": ["config"],
        "verbosity": 2,
    }


def task_pull_fama_french():
    """Download Fama-French factors and benchmark deciles (public)."""
    return {
        "actions": ["python ./src/pull_fama_french.py"],
        "file_dep": src("pull_fama_french.py"),
        "targets": [*FRENCH, DATA_DIR / "french_manifest.json"],
        "task_dep": ["config"],
        "verbosity": 2,
    }


def task_pull_crsp():
    """Pull CRSP CIZ daily (by year), monthly and delisting data."""
    return {
        "actions": ["python ./src/pull_crsp.py all"],
        "file_dep": src("pull_crsp.py", "wrds_sources.py"),
        "targets": [
            *CRSP_DAILY,
            DATA_DIR / "crsp_monthly.parquet",
            DATA_DIR / "crsp_delist.parquet",
        ],
        "uptodate": [config_changed(settings_signature("PULL_START_DATE", "END_DATE"))],
        "task_dep": ["inspect_wrds"],
        "verbosity": 2,
    }


def task_pull_compustat():
    """Pull Compustat annual fundamentals and the CCM link."""
    return {
        "actions": ["python ./src/pull_compustat.py"],
        "file_dep": src("pull_compustat.py", "wrds_sources.py"),
        "targets": [
            DATA_DIR / "compustat_funda.parquet",
            DATA_DIR / "ccm_link.parquet",
        ],
        "uptodate": [config_changed(settings_signature("START_DATE", "END_DATE"))],
        "task_dep": ["inspect_wrds"],
        "verbosity": 2,
    }


def task_pull_ibes():
    """Pull I/B/E/S consensus, actuals and link (for SUE)."""
    return {
        "actions": ["python ./src/pull_ibes.py"],
        "file_dep": src("pull_ibes.py", "wrds_sources.py"),
        "targets": [DATA_DIR / f"ibes_{n}.parquet" for n in ("consensus", "actuals", "link")],
        "uptodate": [config_changed(settings_signature("START_DATE", "END_DATE"))],
        "task_dep": ["inspect_wrds"],
        "verbosity": 2,
    }


def task_pull_taq():
    """WRDS-side TAQ aggregation on deterministically sampled days."""
    return {
        "actions": ["python ./src/pull_taq.py"],
        "file_dep": src("pull_taq.py", "wrds_sources.py", "settings.py"),
        "task_dep": ["inspect_wrds", "config"],
        "targets": [
            DATA_DIR / "taq_sampled_days.parquet",
            DATA_DIR / "taq_pull_errors.csv",
        ],
        "uptodate": [
            config_changed(
                settings_signature(
                    "START_DATE",
                    "END_DATE",
                    "TAQ_START_DATE",
                    "TAQ_DAYS_PER_MONTH",
                    "TAQ_SEED",
                    "TAQ_SMALL_TRADE_USD",
                    "TAQ_LARGE_TRADE_USD",
                    "TAQ_CLOSE_GRACE_SECONDS",
                )
            )
        ],
        "verbosity": 2,
    }


# ------------------------------------------------------------------ cleaning
def task_clean_crsp():
    """Daily overnight/intraday components and the monthly stock panel."""
    return {
        "actions": ["python ./src/clean_crsp.py"],
        "file_dep": [
            *src("clean_crsp.py", "return_decomposition.py", "wrds_sources.py"),
            *CRSP_DAILY,
            DATA_DIR / "crsp_delist.parquet",
        ],
        "targets": [
            MONTHLY_PANEL,
            DATA_DIR / "crsp_clean_log.parquet",
            DATA_DIR / "crsp_exchange_coverage.parquet",
            *COMPONENTS,
        ],
        "uptodate": [config_changed(settings_signature("OPEN_RANGE_CHECK", "MIN_PRICE"))],
        "verbosity": 2,
    }


def task_clean_compustat():
    """Dated annual accounting characteristics keyed by permno."""
    return {
        "actions": ["python ./src/clean_compustat.py"],
        "file_dep": [
            *src("clean_compustat.py"),
            DATA_DIR / "compustat_funda.parquet",
            DATA_DIR / "ccm_link.parquet",
        ],
        "targets": [DATA_DIR / "compustat_characteristics.parquet"],
    }


def task_clean_ibes():
    """Standardized unexpected earnings (SUE)."""
    return {
        "actions": ["python ./src/clean_ibes.py"],
        "file_dep": [
            *src("clean_ibes.py"),
            MONTHLY_PANEL,
            *[DATA_DIR / f"ibes_{n}.parquet" for n in ("consensus", "actuals", "link")],
        ],
        "targets": [DATA_DIR / "sue.parquet"],
    }


def task_build_characteristics():
    """Monthly characteristic panel for the Table 2 strategies."""
    return {
        "actions": ["python ./src/build_characteristics.py"],
        "file_dep": [
            *src("build_characteristics.py"),
            MONTHLY_PANEL,
            *COMPONENTS,
            *FRENCH,
            DATA_DIR / "compustat_characteristics.parquet",
            DATA_DIR / "sue.parquet",
            MANUAL_DATA_DIR / "mg20_industries.csv",
        ],
        "targets": [CHARS],
        "uptodate": [config_changed(settings_signature("BETA_DIMSON_LAGS", "MIN_DAILY_OBS_12M"))],
        "verbosity": 2,
    }


# ------------------------------------------------------------------ exhibits
EXHIBIT_PARAMS = (
    "START_DATE",
    "PAPER_END_DATE",
    "POST_START_DATE",
    "END_DATE",
    "NW_LAGS",
    "MIN_PRICE",
    "NYSE_SIZE_CUTOFF_PCT",
    "N_PORTFOLIOS",
    "RF_COMPONENT_CONVENTION",
)


def task_table1():
    """Table 1 for each window."""
    for w in WINDOWS:
        yield {
            "name": w,
            "actions": [f"python ./src/run_persistence.py table1 --window={w}"],
            "file_dep": [
                *CORE_LIB,
                *src("run_persistence.py", "persistence.py"),
                MONTHLY_PANEL,
                FRENCH[0],
            ],
            "targets": [
                RESULTS / f"table1_{w}.parquet",
                RESULTS / f"table1_series_{w}.parquet",
                TABLES / f"table1_{w}.tex",
            ],
            "uptodate": [config_changed(settings_signature(*EXHIBIT_PARAMS))],
            "clean": True,
        }


def task_figure2_series():
    """Monthly 10-1 returns for 4 tests x 60 lags (computed once for all windows)."""
    return {
        "actions": ["python ./src/run_persistence.py figure2_series"],
        "file_dep": [*CORE_LIB, *src("run_persistence.py", "persistence.py"), MONTHLY_PANEL],
        "targets": [RESULTS / "figure2_series.parquet"],
        "uptodate": [config_changed(settings_signature(*EXHIBIT_PARAMS, "FIG2_MAX_LAG"))],
        "clean": True,
        "verbosity": 2,
    }


def task_figure2():
    """Figure 2 t-statistics and plots for each window."""
    for w in WINDOWS:
        yield {
            "name": w,
            "actions": [f"python ./src/run_persistence.py figure2 --window={w}"],
            "file_dep": [
                *CORE_LIB,
                *src("run_persistence.py", "persistence.py"),
                RESULTS / "figure2_series.parquet",
                FRENCH[0],
            ],
            "targets": [
                RESULTS / f"figure2_{w}.parquet",
                FIGURES / f"figure2_{w}.png",
                FIGURES / f"figure2_{w}.html",
            ],
            "uptodate": [config_changed(settings_signature(*EXHIBIT_PARAMS))],
            "clean": True,
        }


def task_strategy_series():
    """Monthly long-short series of CRSP + 13 strategies (computed once)."""
    return {
        "actions": ["python ./src/run_table2.py series"],
        "file_dep": [*CORE_LIB, *src("run_table2.py", "strategies.py"), CHARS],
        "targets": [RESULTS / "strategy_series.parquet"],
        "uptodate": [config_changed(settings_signature(*EXHIBIT_PARAMS))],
        "clean": True,
        "verbosity": 2,
    }


def task_table2():
    """Table 2 for each window."""
    for w in WINDOWS:
        yield {
            "name": w,
            "actions": [f"python ./src/run_table2.py table --window={w}"],
            "file_dep": [
                *CORE_LIB,
                *src("run_table2.py", "strategies.py"),
                RESULTS / "strategy_series.parquet",
                FRENCH[0],
            ],
            "targets": [RESULTS / f"table2_{w}.parquet", TABLES / f"table2_{w}.tex"],
            "uptodate": [config_changed(settings_signature(*EXHIBIT_PARAMS))],
            "clean": True,
        }


def task_taq_figures():
    """Figures 1 and 3 (volume shares) for each window."""
    for w in WINDOWS:
        targets = [
            RESULTS / f"volume_shares_{w}.parquet",
            RESULTS / f"volume_shares_monthly_{w}.parquet",
            RESULTS / f"volume_coverage_{w}.parquet",
            FIGURES / f"figure1_{w}.png",
            FIGURES / f"figure1_{w}.html",
        ]
        if w == "paper":
            targets.append(TABLES / "figure3_status.tex")
            if FULL_LEGACY_TAQ:
                targets.append(FIGURES / "figure3_paper.png")
        yield {
            "name": w,
            "actions": [f"python ./src/run_taq_figures.py --window={w}"],
            "file_dep": [
                *CORE_LIB,
                *src("run_taq_figures.py", "volume_shares.py", "pull_taq.py"),
                DATA_DIR / "taq_sampled_days.parquet",
            ],
            "targets": targets,
            "uptodate": [
                config_changed(
                    settings_signature("START_DATE", "PAPER_END_DATE", "END_DATE", "FIG3_END_DATE")
                )
            ],
            "clean": True,
        }


def task_taq_regimes():
    """Average TAQ half-hour profiles around the prespecified regime dates."""
    return {
        "actions": ["python ./src/run_taq_figures.py --regimes"],
        "file_dep": [
            *CORE_LIB,
            *src("run_taq_figures.py", "volume_shares.py", "pull_taq.py"),
            DATA_DIR / "taq_sampled_days.parquet",
        ],
        "targets": [
            RESULTS / "taq_regimes.parquet",
            TABLES / "taq_regimes.tex",
            FIGURES / "figure1_regimes.png",
            FIGURES / "figure1_regimes.html",
            RESULTS / "trade_size_modern.parquet",
            FIGURES / "trade_size_modern.png",
            FIGURES / "trade_size_modern.html",
        ],
        "clean": True,
    }


# ------------------------------------------------------------------ extension / checks
def task_extension():
    """Factor library, OOS TugOfWar test, regime tests, monitor."""
    return {
        "actions": ["python ./src/run_extension.py"],
        "file_dep": [
            *CORE_LIB,
            *src("run_extension.py", "tugofwar.py", "strategies.py"),
            RESULTS / "strategy_series.parquet",
            RESULTS / "table1_series_full.parquet",
            FRENCH[0],
        ],
        "targets": [
            OUTPUT_DIR / "factor_library.csv",
            RESULTS / "factor_library.parquet",
            RESULTS / "ext_oos.parquet",
            RESULTS / "ext_monitor.parquet",
            RESULTS / "ext_table5_insample.parquet",
            RESULTS / "ext_joint_tests.parquet",
            RESULTS / "ext_timing.parquet",
            RESULTS / "ext_regime_alphas.parquet",
            RESULTS / "ext_regime_shift.parquet",
            RESULTS / "ext_regime_tow.parquet",
            OUTPUT_DIR / "factor_timing.csv",
            FIGURES / "ext_factor_timing.png",
            FIGURES / "ext_factor_timing.html",
            *[
                TABLES / f"ext_{x}.tex"
                for x in ("table5_insample", "timing", "regime_shift", "regime_tow", "monitor")
            ],
            TABLES / "ext_oos.tex",
            FIGURES / "ext_rolling_on_minus_id.png",
            FIGURES / "ext_tugofwar_history.png",
            FIGURES / "ext_tugofwar_history.html",
            FIGURES / "ext_rolling_on_minus_id.html",
        ],
        "uptodate": [
            config_changed(
                settings_signature(
                    "EWMA_HALF_LIFE",
                    "ZERO_COMMISSION_DATE",
                    "RETAIL_REGIME_START",
                    "RETAIL_REGIME_END",
                    *EXHIBIT_PARAMS,
                )
            )
        ],
        "clean": True,
    }


def task_case_study():
    """Summarize the January–February 2021 episode and nearby market regimes."""
    first = config("CASE_STUDY_START").year - 1
    selected = [
        (raw, cleaned)
        for year, raw, cleaned in zip(range(START, END + 1), CRSP_DAILY, COMPONENTS, strict=True)
        if year >= first
    ]
    return {
        "actions": ["python ./src/case_study.py"],
        "file_dep": [
            *CORE_LIB,
            *src("case_study.py", "clean_crsp.py", "pull_crsp.py"),
            *[file for pair in selected for file in pair],
        ],
        "targets": [
            RESULTS / "case_study_daily.parquet",
            RESULTS / "case_study_summary.parquet",
            TABLES / "case_study_summary.tex",
            FIGURES / "case_study.png",
            FIGURES / "case_study.html",
        ],
        "uptodate": [
            config_changed(
                settings_signature(
                    "CASE_STUDY_START",
                    "EPISODE_START",
                    "EPISODE_END",
                    "CASE_STUDY_TICKERS",
                    "ZERO_COMMISSION_DATE",
                    "END_DATE",
                )
            )
        ],
        "clean": True,
    }


def task_validation():
    """Data validation checks, table and figure."""
    return {
        "actions": ["python ./src/validation.py"],
        "file_dep": [
            *CORE_LIB,
            *src("validation.py", "tolerances.py"),
            MONTHLY_PANEL,
            CHARS,
            DATA_DIR / "crsp_monthly.parquet",
            DATA_DIR / "crsp_clean_log.parquet",
            DATA_DIR / "crsp_exchange_coverage.parquet",
            DATA_DIR / "taq_sampled_days.parquet",
            *CRSP_DAILY,
            *FRENCH,
        ],
        "targets": [
            RESULTS / "validation_checks.parquet",
            RESULTS / "validation_by_year.parquet",
            TABLES / "validation_checks.tex",
            FIGURES / "validation_coverage.png",
            FIGURES / "validation_open_by_exchange.png",
            RESULTS / "exchange_open_coverage.parquet",
            RESULTS / "delisting_coverage.parquet",
            TABLES / "validation_by_year.tex",
        ],
        "clean": True,
    }


def task_replication_checks():
    """Compare results with the paper under committed tolerances."""
    deps = [
        RESULTS / f"{n}.parquet"
        for n in (
            "table1_paper",
            "figure2_paper",
            "table2_paper",
            "volume_shares_paper",
            "volume_coverage_paper",
            "table1_post",
            "table2_post",
            "table1_series_full",
            "strategy_series",
        )
    ]
    return {
        "actions": ["python ./src/replication_checks.py"],
        "file_dep": [
            *CORE_LIB,
            *src(
                "replication_checks.py",
                "tolerances.py",
                "paper_values.py",
                "persistence.py",
                "strategies.py",
            ),
            *deps,
            FRENCH[0],
        ],
        "uptodate": [
            config_changed(settings_signature("PUBLICATION_WINDOW_START_DATE", "END_DATE"))
        ],
        "targets": [
            RESULTS / "replication_checks.parquet",
            RESULTS / "update_verdicts.parquet",
            RESULTS / "update_verdicts_publication.parquet",
            TABLES / "replication_summary.tex",
            TABLES / "replication_misses.tex",
            RESULTS / "replication_misses.parquet",
            TABLES / "update_verdicts.tex",
        ],
        "clean": True,
    }


# ------------------------------------------------------------------ report, notebook, site
REPORT_INPUTS = [
    *[TABLES / f"table1_{w}.tex" for w in WINDOWS],
    *[TABLES / f"table2_{w}.tex" for w in WINDOWS],
    *[FIGURES / f"figure2_{w}.png" for w in WINDOWS],
    *[FIGURES / f"figure1_{w}.png" for w in WINDOWS],
    *([FIGURES / "figure3_paper.png"] if FULL_LEGACY_TAQ else []),
    TABLES / "figure3_status.tex",
    TABLES / "case_study_summary.tex",
    FIGURES / "case_study.png",
    TABLES / "replication_misses.tex",
    TABLES / "replication_summary.tex",
    TABLES / "taq_regimes.tex",
    FIGURES / "figure1_regimes.png",
    FIGURES / "trade_size_modern.png",
    TABLES / "validation_checks.tex",
    TABLES / "validation_by_year.tex",
    FIGURES / "validation_open_by_exchange.png",
    FIGURES / "validation_coverage.png",
    *[
        TABLES / f"ext_{x}.tex"
        for x in ("oos", "table5_insample", "timing", "regime_shift", "regime_tow", "monitor")
    ],
    TABLES / "update_verdicts.tex",
    FIGURES / "ext_rolling_on_minus_id.png",
    FIGURES / "ext_tugofwar_history.png",
    FIGURES / "ext_factor_timing.png",
    *[
        RESULTS / f"{x}.parquet"
        for x in (
            "replication_checks",
            "update_verdicts",
            "update_verdicts_publication",
            "validation_checks",
            "delisting_coverage",
            "taq_regimes",
            "ext_monitor",
            "ext_oos",
            "ext_joint_tests",
            "ext_table5_insample",
            "ext_timing",
            "ext_regime_tow",
            "ext_regime_shift",
            *[f"table1_{w}" for w in WINDOWS],
            *[f"table2_{w}" for w in WINDOWS],
            *[f"figure2_{w}" for w in WINDOWS],
            *[f"volume_shares_{w}" for w in WINDOWS],
            *[f"volume_coverage_{w}" for w in WINDOWS],
        )
    ],
]


def task_report_stats():
    """Write every report statistic as a LaTeX macro (_output/stats.tex)."""
    return {
        "actions": ["python ./src/generate_report_stats.py"],
        "file_dep": [
            *src("generate_report_stats.py", "exhibit_common.py", "tolerances.py"),
            *REPORT_INPUTS,
        ],
        "targets": [OUTPUT_DIR / "stats.tex"],
        "clean": True,
    }


def task_compile_latex_docs():
    """Compile reports/report.tex to PDF."""
    engine = environ.get("P5_LATEX_ENGINE", "latexmk")
    actions = (
        [(compile_with_tectonic, [])]
        if engine == "tectonic"
        else [
            "latexmk -pdf -halt-on-error -cd ./reports/report.tex",
            "latexmk -c -cd ./reports/report.tex",
        ]
    )
    return {
        "actions": actions,
        "uptodate": [config_changed({"latex_engine": engine})],
        "file_dep": [
            "./reports/report.tex",
            "./reports/bibliography.bib",
            OUTPUT_DIR / "stats.tex",
            *REPORT_INPUTS,
        ],
        "targets": ["./reports/report.pdf"],
        "clean": True,
    }


def compile_with_tectonic():
    """Build the report in its own directory using the Tectonic engine."""
    subprocess.run(["tectonic", "--untrusted", "report.tex"], cwd="reports", check=True)


def move_file(origin, destination):
    """Move a file, replacing the destination (works on Windows and Unix)."""
    Path(destination).parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(origin, destination)
    Path(origin).unlink()


def jupyter_execute(nb):
    """Execute a notebook in place."""
    return f"jupyter nbconvert --execute --to notebook --ClearMetadataPreprocessor.enabled=True --inplace {nb}"


NOTEBOOKS = {
    "01_tour_of_data_and_results.ipynb.py": [
        MONTHLY_PANEL,
        *REPORT_INPUTS,
        RESULTS / "factor_library.parquet",
    ]
}


def task_run_notebooks():
    """Convert jupytext notebooks, execute them and export HTML."""
    for name, deps in NOTEBOOKS.items():
        py = Path("./src") / name
        nb = py.with_suffix("")
        yield {
            "name": name,
            "actions": [
                f"jupytext --to notebook --output {nb} {py}",
                jupyter_execute(nb),
                f"jupyter nbconvert --to html --output-dir={OUTPUT_DIR} {nb}",
                (move_file, [nb, OUTPUT_DIR / nb.name]),
            ],
            "file_dep": [py, *deps],
            "targets": [OUTPUT_DIR / f"{nb.stem}.html", OUTPUT_DIR / nb.name],
            "clean": True,
        }


def task_build_chartbook_site():
    """Build the ChartBook documentation site into ./docs."""
    with open("chartbook.toml", "rb") as manifest:
        config_map = tomllib.load(manifest)
    assets = [
        Path(entry["path"])
        for section in ("dataframes", "charts", "notebooks")
        for entry in config_map[section].values()
        if "path" in entry
    ]
    return {
        "actions": ["chartbook docs build -f"],
        "file_dep": [
            "./README.md",
            "./chartbook.toml",
            *Path("./docs_src").rglob("*.md"),
            *assets,
            OUTPUT_DIR / "01_tour_of_data_and_results.ipynb",
            *[
                FIGURES / f"{x}.html"
                for x in (
                    "figure1_paper",
                    "figure1_regimes",
                    "trade_size_modern",
                    "figure2_paper",
                    "ext_rolling_on_minus_id",
                    "ext_tugofwar_history",
                    "ext_factor_timing",
                )
            ],
            RESULTS / "factor_library.parquet",
            *[
                RESULTS / f"{x}.parquet"
                for x in ("exchange_open_coverage", "ext_timing", "taq_regimes")
            ],
            *REPORT_INPUTS,
        ],
        "targets": ["./docs/index.html"],
        "clean": True,
    }


# ------------------------------------------------------------------ tests
def task_run_pytest():
    """Unit tests and doctests (synthetic data only; must pass)."""
    out = OUTPUT_DIR / "pytest_results.xml"
    return {
        "actions": [(run_unit_tests, [out])],
        "file_dep": [*Path("./src").glob("*.py"), *Path("./tests").glob("*.py")],
        "targets": [out],
        "task_dep": ["config"],
        "verbosity": 2,
    }


def task_empirical_tests():
    """Replication and validation tests on real data; results recorded, failures reported.

    A failed comparison means a result outside the committed tolerance. It is
    reported in pytest_empirical.xml and in the report rather than stopping
    the pipeline, so a clean clone still builds every exhibit.
    """
    out = OUTPUT_DIR / "pytest_empirical.xml"

    return {
        "actions": [(run_empirical_tests, [out])],
        "file_dep": [
            *src("tolerances.py"),
            Path("./tests/test_empirical.py"),
            Path("./tests/test_replication_vs_paper.py"),
            *src("paper_values.py"),
            RESULTS / "replication_checks.parquet",
            RESULTS / "validation_checks.parquet",
        ],
        "targets": [out],
        "verbosity": 2,
    }


def run_unit_tests(out):
    """Run credential-free tests using the same interpreter as the pipeline."""
    subprocess.run([sys.executable, "-m", "pytest", f"--junitxml={out}"], check=True)


def run_empirical_tests(out):
    """Record numerical discrepancies while failing on test-runner errors."""
    code = subprocess.run(
        [
            sys.executable,
            "-m",
            "pytest",
            "-m",
            "data",
            "tests/test_empirical.py",
            "tests/test_replication_vs_paper.py",
            f"--junitxml={out}",
        ]
    ).returncode
    if code not in (0, 1):
        raise RuntimeError(f"Empirical test runner exited with code {code}")
    print(f"Empirical checks exit code {code}; full results in {out}")
