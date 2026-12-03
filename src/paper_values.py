"""Published numbers from Lou, Polk and Skouras (2019), TRANSCRIBED BY HAND.

TRANSCRIPTION HAZARD -- read before editing
-------------------------------------------
* Every value here was typed from the published article (JFE 134(1), 2019):
  Table 1 (p. 197), Table 2 (p. 200), Section 3 text (p. 195). A typo here
  silently moves a replication target. Edit only with the page open, and
  record who checked what in the log at the bottom.
* Units: decimals per month (the paper prints percent); t-statistics as printed.
* This module must not import anything from the pipeline. It is data, not code.
  The pipeline never reads it; only tests, replication checks and the report
  (as reference values) do.
"""

# --------------------------------------------------------------- Table 1 (p. 197)
# (panel, component, leg, model) -> (estimate in decimals, t-statistic)
# panel A: sorted on lagged one-month overnight return; B: on intraday return.
# component: which return is measured in the holding month. leg: decile 1, 10, 10-1 ("ls").
TABLE1_PAPER = {
    ("A", "overnight", "1", "excess"): (-0.0151, -7.76),
    ("A", "overnight", "1", "capm"): (-0.0170, -9.88),
    ("A", "overnight", "1", "ff3"): (-0.0173, -9.77),
    ("A", "overnight", "10", "excess"): (0.0196, 8.17),
    ("A", "overnight", "10", "capm"): (0.0173, 8.60),
    ("A", "overnight", "10", "ff3"): (0.0174, 8.69),
    ("A", "overnight", "ls", "excess"): (0.0347, 16.57),
    ("A", "overnight", "ls", "capm"): (0.0342, 16.57),
    ("A", "overnight", "ls", "ff3"): (0.0347, 16.83),
    ("A", "intraday", "1", "excess"): (0.0162, 4.76),
    ("A", "intraday", "1", "capm"): (0.0123, 4.55),
    ("A", "intraday", "1", "ff3"): (0.0106, 4.15),
    ("A", "intraday", "10", "excess"): (-0.0163, -4.74),
    ("A", "intraday", "10", "capm"): (-0.0207, -8.58),
    ("A", "intraday", "10", "ff3"): (-0.0196, -9.03),
    ("A", "intraday", "ls", "excess"): (-0.0324, -9.34),
    ("A", "intraday", "ls", "capm"): (-0.0330, -9.00),
    ("A", "intraday", "ls", "ff3"): (-0.0302, -9.74),
    ("B", "overnight", "1", "excess"): (0.0159, 5.51),
    ("B", "overnight", "1", "capm"): (0.0132, 5.28),
    ("B", "overnight", "1", "ff3"): (0.0135, 5.04),
    ("B", "overnight", "10", "excess"): (-0.0022, -1.20),
    ("B", "overnight", "10", "capm"): (-0.0041, -2.68),
    ("B", "overnight", "10", "ff3"): (-0.0042, -2.64),
    ("B", "overnight", "ls", "excess"): (-0.0181, -8.44),
    ("B", "overnight", "ls", "capm"): (-0.0173, -8.16),
    ("B", "overnight", "ls", "ff3"): (-0.0177, -7.89),
    ("B", "intraday", "1", "excess"): (-0.0151, -3.45),
    ("B", "intraday", "1", "capm"): (-0.0204, -6.58),
    ("B", "intraday", "1", "ff3"): (-0.0214, -6.95),
    ("B", "intraday", "10", "excess"): (0.0069, 2.51),
    ("B", "intraday", "10", "capm"): (0.0032, 1.76),
    ("B", "intraday", "10", "ff3"): (0.0027, 1.57),
    ("B", "intraday", "ls", "excess"): (0.0219, 6.72),
    ("B", "intraday", "ls", "capm"): (0.0236, 7.56),
    ("B", "intraday", "ls", "ff3"): (0.0241, 7.70),
}

# --------------------------------------------------------------- Table 2 (p. 200)
# strategy -> {component: (estimate, t)}. CRSP row: excess returns; others: CAPM alphas.
TABLE2_PAPER = {
    "CRSP": {"overnight": (0.0055, 3.62), "intraday": (0.0038, 1.87)},
    "ME": {"overnight": (0.0011, 0.75), "intraday": (0.0043, 1.85)},
    "BM": {"overnight": (-0.0010, -0.67), "intraday": (0.0048, 2.21)},
    "MOM": {"overnight": (0.0098, 3.84), "intraday": (-0.0002, -0.06)},
    "SUE": {"overnight": (0.0056, 3.20), "intraday": (0.0021, 0.70)},
    "INDMOM": {"overnight": (0.0107, 6.47), "intraday": (-0.0063, -2.03)},
    "ROE": {"overnight": (-0.0095, -6.25), "intraday": (0.0142, 5.58)},
    "INV": {"overnight": (-0.0028, -2.10), "intraday": (0.0097, 4.39)},
    "BETA": {"overnight": (-0.0049, -2.17), "intraday": (0.0070, 2.40)},
    "IVOL": {"overnight": (-0.0146, -5.23), "intraday": (0.0248, 6.21)},
    "ISSUE": {"overnight": (-0.0052, -3.27), "intraday": (0.0113, 6.13)},
    "ACCRUALS": {"overnight": (-0.0047, -3.25), "intraday": (0.0110, 4.73)},
    "TURNOVER": {"overnight": (-0.0029, -1.98), "intraday": (0.0057, 2.58)},
    "STR": {"overnight": (0.0093, 4.28), "intraday": (-0.0105, -3.25)},
}

# --------------------------------------------------------------- Figure 2 (p. 199)
# Each curve keeps one sign throughout in the published figure.
FIG2_SIGNS = {
    "overnight->overnight": 1,
    "overnight->intraday": -1,
    "intraday->overnight": -1,
    "intraday->intraday": 1,
}
# Lag-1 points equal Table 1 excess-return t-statistics (how we identified the statistic).
FIG2_LAG1_T = {
    "overnight->overnight": 16.57,
    "overnight->intraday": -9.34,
    "intraday->overnight": -8.44,
    "intraday->intraday": 6.72,
}

# --------------------------------------------------------------- Figures 1 and 3 (pp. 195, 207)
FIG1_FIRST_BUCKET = 0.1425  # "about 14.25%" of dollar volume in the first half hour (p. 195 text)

# --------------------------------------------------------------- Robustness quoted in text (p. 197)
# Table 1 overnight 10-1 three-factor alpha with the opening-quote midpoint as the open.
MIDQUOTE_OPEN_OVERNIGHT_FF3 = (0.0188, 8.75)

# --------------------------------------------------------------- Transcription log
# 2026-11-26  Tables 1-2 transcribed from the published PDF and checked cell by cell
#             against screenshots of pp. 197 and 200 (group member to re-verify: ______).
