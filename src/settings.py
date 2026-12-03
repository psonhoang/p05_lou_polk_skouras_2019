"""Load project configurations from .env files or from the command line.

Provides easy access to paths and credentials used in the project.
Meant to be used as an imported module.

If `settings.py` is run on its own, it will create the appropriate
directories.

For information about the rationale behind decouple and this module,
see https://pypi.org/project/python-decouple/

Note that decouple mentions that it will help to ensure that
the project has "only one configuration module to rule all your instances."
This is achieved by putting all the configuration into the `.env` file.
You can have different sets of variables for difference instances,
such as `.env.development` or `.env.production`. You would only
need to copy over the settings from one into `.env` to switch
over to the other configuration, for example.


Example
-------
Create a file called `myexample.py` with the following content:
```
from settings import config
DATA_DIR = config("DATA_DIR")

print(f"Using DATA_DIR: {DATA_DIR}")
```
and run
```
$ python myexample.py --DATA_DIR=/path/to/data
/path/to/data
```
and compare to
```
$ export DATA_DIR=/path/to/other
$ python myexample.py
/path/to/other
```

"""

import sys
from datetime import datetime
from pathlib import Path
from platform import system

try:  # python-decouple is the declared dependency (requirements.txt)
    from decouple import config as _config
except ImportError:  # pragma: no cover - minimal fallback so tests import cleanly
    import os

    def _config(var_name, default=None, cast=None):
        """Fallback reader used only when python-decouple is not installed."""
        if var_name in os.environ:
            value = os.environ[var_name]
            return cast(value) if cast is not None else value
        if default is None:
            raise KeyError(var_name)
        return default


def find_all_caps_cli_vars(argv=sys.argv):
    """Find all command line arguments that are all caps.

    Find all command line arguments that are all caps and defined
    with a long option, for example, --DATA_DIR or --MANUAL_DATA_DIR.
    When that option is found, the value of the option is returned.

    For example, if the command line is:
    ```
    python settings.py --DATA_DIR=/path/to/data --MANUAL_DATA_DIR=/path/to/manual_data
    ```
    Then the function will return:
    ```
    {'DATA_DIR': '/path/to/data', 'MANUAL_DATA_DIR': '/path/to/manual_data'}
    ```

    For example:
    ```
    argv = [
        '/opt/homebrew/Caskroom/mambaforge/base/envs/ftsf/lib/python3.12/site-packages/ipykernel_launcher.py',
        '--f=/Users/jbejarano/Library/Jupyter/runtime/kernel-v37ea18e94713e364855d5610175b766ee99909eab.json',
        '--DATA_DIR=/path/to/data',
        '--MANUAL_DATA_DIR=/path/to/manual_data'
    ]
    cli_vars = find_all_caps_cli_vars(argv)
    cli_vars
    {'DATA_DIR': '/path/to/data', 'MANUAL_DATA_DIR': '/path/to/manual_data'}
    ```
    """
    result = {}
    i = 0
    while i < len(argv):
        arg = argv[i]
        # Handle --VAR=value format
        if arg.startswith("--") and "=" in arg and arg[2:].split("=")[0].isupper():
            var_name, value = arg[2:].split("=", 1)
            result[var_name] = value
        # Handle --VAR value format (where value is the next argument)
        elif arg.startswith("--") and arg[2:].isupper() and i + 1 < len(argv):
            var_name = arg[2:]
            value = argv[i + 1]
            # Only use this value if it doesn't look like another option
            if not value.startswith("--"):
                result[var_name] = value
                i += 1  # Skip the next argument since we used it as a value
        i += 1
    return result


cli_vars = find_all_caps_cli_vars()

########################################################
## Define defaults
########################################################
defaults = {}

# Absolute path to root directory of the project
if "BASE_DIR" in cli_vars:
    defaults["BASE_DIR"] = Path(cli_vars["BASE_DIR"])
else:
    defaults["BASE_DIR"] = Path(__file__).absolute().parent.parent


# OS type
def get_os():
    os_name = system()
    if os_name == "Windows":
        return "windows"
    elif os_name == "Darwin" or os_name == "Linux":
        return "nix"
    else:
        return "unknown"


if "OS_TYPE" in cli_vars:
    defaults["OS_TYPE"] = cli_vars["OS_TYPE"]
else:
    defaults["OS_TYPE"] = get_os()


## Stata executable
def get_stata_exe():
    """Get the name of the Stata executable based on the OS type."""
    if defaults["OS_TYPE"] == "windows":
        return "StataMP-64.exe"
    elif defaults["OS_TYPE"] == "nix":
        return "stata-mp"
    else:
        raise ValueError("Unknown OS type")


if "STATA_EXE" in cli_vars:
    defaults["STATA_EXE"] = cli_vars["STATA_EXE"]
else:
    defaults["STATA_EXE"] = get_stata_exe()

## Dates
# Analysis dates are COMMITTED CONSTANTS. They are never read from .env or the
# command line, so the same commit always produces the same output.
# The paper's sample is 1993-01 through 2013-12 (Lou, Polk, Skouras 2019, Sec. 3).
# END_DATE is the last month-end of the most recent complete CRSP annual release
# we target; it was fixed on 2026-11-26 before any full-sample results were seen.
ANALYSIS_DATES = {
    "START_DATE": datetime(1993, 1, 1),
    "PAPER_END_DATE": datetime(2013, 12, 31),
    "POST_START_DATE": datetime(2014, 1, 1),
    "PUBLICATION_WINDOW_START_DATE": datetime(2019, 10, 1),
    "END_DATE": datetime(2025, 12, 31),
    # Daily CRSP history needed before START_DATE for 12-month look-back signals
    # (beta, ivol, momentum, turnover). CRSP daily opens start in 1992.
    "PULL_START_DATE": datetime(1991, 1, 1),
    # TAQ windows from the paper: Fig. 1 is 1993-2013, Fig. 3 is 1993-2000.
    "FIG3_END_DATE": datetime(2000, 12, 31),
    # First complete month supported by the Daily TAQ accessible on WRDS.
    "TAQ_START_DATE": datetime(2003, 10, 1),
    # Extension regime dates (pitch.md; extension scope subject to instructor sign-off)
    "ZERO_COMMISSION_DATE": datetime(2019, 10, 1),
    "CASE_STUDY_START": datetime(2019, 1, 1),
    "EPISODE_START": datetime(2021, 1, 4),
    "EPISODE_END": datetime(2021, 2, 26),
    "RETAIL_REGIME_START": datetime(2020, 1, 1),
    "RETAIL_REGIME_END": datetime(2021, 12, 31),
}
defaults.update(ANALYSIS_DATES)

## Methodology parameters (committed; changing one re-runs dependent doit tasks)
METHOD_PARAMS = {
    "NW_LAGS": 12,  # Newey-West lags, "corrected for serial-dependence with 12 lags"
    "MIN_PRICE": 5.0,  # exclude stocks priced below $5 at formation
    "NYSE_SIZE_CUTOFF_PCT": 20,  # exclude bottom NYSE size quintile at formation
    "N_PORTFOLIOS": 10,  # deciles
    "FIG2_MAX_LAG": 60,  # Fig. 2 event months 1..60
    "EWMA_HALF_LIFE": 60,  # TugOfWar EWMA half-life, months (Sec. 4.4)
    "BETA_DIMSON_LAGS": 3,  # Table 2 BETA: three lags of the market, summed
    "MIN_DAILY_OBS_12M": 120,  # min daily obs in a 12-month window for beta/ivol
    "OPEN_RANGE_CHECK": True,  # treat CRSP open outside [low, high] as missing
    # Risk-free convention for overnight/intraday "excess" returns: subtract the
    # full monthly rf from each component ("full"), as the Table 1 caption reads.
    "RF_COMPONENT_CONVENTION": "full",
    # TAQ: WRDS-side aggregation on a deterministic sample of trading days
    "CASE_STUDY_TICKERS": ("GME", "AMC"),
    "TAQ_DAYS_PER_MONTH": 2,
    "TAQ_SEED": 20191001,
    "TAQ_SMALL_TRADE_USD": 5000.0,
    "TAQ_LARGE_TRADE_USD": 50000.0,
    "TAQ_CLOSE_GRACE_SECONDS": 300,  # 16:00:00-16:05:00 prints go to the last bucket
}
defaults.update(METHOD_PARAMS)


## File paths
def if_relative_make_abs(path):
    """If a relative path is given, make it absolute, assuming
    that it is relative to the project root directory (BASE_DIR)

    Example
    -------
    ```
    if_relative_make_abs(Path('_data'))
    WindowsPath('C:/Users/jdoe/GitRepositories/cookiecutter_chartbook/_data')

    if_relative_make_abs(Path("C:/Users/jdoe/GitRepositories/cookiecutter_chartbook/_output"))
    WindowsPath('C:/Users/jdoe/GitRepositories/cookiecutter_chartbook/_output')
    ```
    """
    path = Path(path)
    abs_path = path.resolve() if path.is_absolute() else (defaults["BASE_DIR"] / path).resolve()
    return abs_path


defaults = {
    "DATA_DIR": if_relative_make_abs(Path("_data")),
    "MANUAL_DATA_DIR": if_relative_make_abs(Path("data_manual")),
    "OUTPUT_DIR": if_relative_make_abs(Path("_output")),
    **defaults,
}


def config(
    var_name,
    default=None,
    cast=None,
    settings_py_defaults=defaults,
    cli_vars=cli_vars,
    convert_dir_vars_to_abs_path=True,
):
    """Config defines a variable that can be used in the project. The definition of variables follows
    an order of precedence:
    1. Command line arguments
    2. Environment variables
    3. Settings.py file
    4. Defaults defined in-line in the local file
    5. Error
    """

    # 0. Analysis dates and methodology parameters are committed constants.
    #    They are deliberately NOT overridable from .env or the command line.
    if var_name in ANALYSIS_DATES or var_name in METHOD_PARAMS:
        return settings_py_defaults[var_name]

    # 1. Command line arguments (highest priority)
    if var_name in cli_vars and cli_vars[var_name] is not None:
        value = cli_vars[var_name]
        # Apply cast if provided
        if cast is not None:
            value = cast(value)
        if "DIR" in var_name and convert_dir_vars_to_abs_path:
            value = if_relative_make_abs(Path(value))
        return value

    # 2. Environment variables through decouple
    # Use decouple but with a sentinel default to detect if it was found
    env_sentinel = object()
    env_value = _config(var_name, default=env_sentinel)
    if env_value is not env_sentinel:
        # Found in environment
        if cast is not None:
            env_value = cast(env_value)
        if "DIR" in var_name and convert_dir_vars_to_abs_path:
            env_value = if_relative_make_abs(Path(env_value))
        return env_value

    # 3. Settings.py defaults dictionary
    if var_name in defaults:
        default_value = defaults[var_name]
        # If default_value is directly usable (not a dict with metadata)
        if cast is not None:
            default_value = cast(default_value)
        return default_value

    # 4. Use the default value provided in the local file. Error if not found
    try:
        return _config(var_name, default=default, cast=cast)
    except Exception as e:
        raise ValueError(
            f"Configuration variable '{var_name}' is not defined. "
            f"Please set it via:\n"
            f"  1. Command line: --{var_name}=value\n"
            f"  2. Environment variable: export {var_name}=value\n"
            f"  3. .env file: {var_name}=value\n"
            f"Original error: {e}"
        ) from e


def create_directories():
    config("DATA_DIR").mkdir(parents=True, exist_ok=True)
    config("OUTPUT_DIR").mkdir(parents=True, exist_ok=True)


if __name__ == "__main__":
    create_directories()
