# Goals

1. **Replicate** Lou, Polk and Skouras (2019): the overnight/intraday decomposition, Table 1,
   Figure 2 (240 t-statistics), Table 2 (CRSP + 13 strategies) and Figures 1 and 3 (TAQ volume),
   on 1993-2013.
2. **Update** every exhibit through the committed `END_DATE` and say whether each result held up
   in the post-2013 sample.
3. **Validate** the data against identities and independent sources (Ken French's market and
   deciles, CRSP's own monthly returns, TAQ) with tolerances fixed in advance.
4. **Extend** (scope pending instructor sign-off; see README): an overnight/intraday factor
   library, a frozen-coefficient out-of-sample test of TugOfWar, zero-commission and 2020-21
   retail regime tests, and a factor monitor.

Success criteria are encoded as tests in `src/tolerances.py` and `tests/test_empirical.py`.
