# 2016 validation source and method notes

- Local analysis-note input: `AN/AN2017_338_v15_excitedlepton_2016.pdf`.
- Final publication: CMS-EXO-18-004, JHEP 04 (2019) 015.
- Recovered card base: the external `230621_limit_updates/{2016e,2016m}`
  directories. Card hashes are recorded row by row in
  `card_vs_publication.csv`.
- The recovered 2016 card slices were also compared numerically with the
  official EXO-23-011 submitted Full Run 2 cards at Git commit
  `08cc032dc895dfc133e416932e37dc620f14447f`; all 24 slices matched.
- AN v15 and publication curve references were recovered from the vector path
  coordinates in the respective PDF figures. The axis transforms are
  logarithmic in mass and cross section. A 6% comparison tolerance is used to
  cover line smoothing, vector coordinate precision, and version-dependent
  asymptotic calculation differences.
- The report uses a comparison chart because curve agreement across mass is
  the principal quantitative question. Exact values remain available in the
  audit tables and CSV files.
- The final publication used the modified frequentist full-CLs method. The
  present 24-point production used Combine `AsymptoticLimits`; comparison to
  the final publication curve is diagnostic and is not part of the asymptotic
  reproduction pass criterion.
- Full-CLs production is intentionally deferred until the historical toy/grid
  settings are recovered. The staged targets are `eeg250` and `mmg1000`,
  followed by the remaining mass points only after both checks pass.
