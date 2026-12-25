# Literature references for AlCl3:urea (experiment and simulation)

Web sweep by the agent, 2026-12-25 (owner: "fazer uma boa varredura na internet"). Used a posteriori
only: no number here changes a reading rule (`docs/claims.md`) or the model.
Level: **read** = full text read (open copy); **excerpt** = abstract or search excerpt only, to be
checked in the paper before it is cited. r = AlCl3:urea molar ratio.

## 1. Speciation: the experimental reference for ID-1, ID-4 and ID-5
From Raman intensities, 25 °C (Angell 2020, SI Table 2, **read**). The authors call them approximate:
the Al2Cl7⁻/AlCl4⁻ cross section (0.78) is that of EMIC-AlCl3, and only these two anions are assumed.

| r | [AlCl4⁻] (M) | [Al2Cl7⁻] (M) | density (g/cm³) | x(AlCl4⁻) * | y * | largest y ** |
|---|---|---|---|---|---|---|
| 1.0 | 3.0 | none | 1.56 | 0.37 | 0.37 | 0.50 |
| 1.4 | 1.5 | 1.7 | 1.60 | 0.17 | 0.35 | 0.36 |

\* Computed here: total Al = ρ/(M(AlCl3) + M(urea)/r) = 8.07 and 9.08 M; y = anions with Al per Al.
\*\* If every cation is [AlCl2(urea)2]⁺: y ≤ 1/(2r), at most 0.50.
- Reading: at r = 1.0 about three quarters of the possible ion pairs exist, between our neut (0) and
  ion (0.5) starts. At r = 1.4 the liquid is close to fully ionised, as the ionA starts.
- Limits: 25 °C against our 333 K. In AlCl3:amide liquids (acetamide, propionamide, butyramide)
  the [AlCl2(amide)2]⁺ population falls with temperature (Paterno 2020, **read**), so x at 333 K
  may be lower. No speciation measured at 333 K was found.
- r = 1.3, Raman: [Al2Cl7⁻]/[AlCl4⁻] = 0.6, [AlCl2(urea)2]⁺/[Al2Cl7⁻] = 2.6 (Angell 2017, **read**).
  No Al2Cl7⁻ at r = 1.0.
- Raman bands: AlCl4⁻ 350 and 445 cm⁻¹, Al2Cl7⁻ 313 and 428 cm⁻¹ (Angell 2020, **read**); 347 and
  310 cm⁻¹ in Angell 2017, where one sentence of the preprint swaps the two.
- ²⁷Al NMR, r = 1.0: 101.5 ppm AlCl4⁻, 88.0 AlCl3(urea), 71.8 [AlCl2(urea)2]⁺, 52.7 AlCl3(urea)2,
  broad and weak (Angell 2017, **read**; assignments after Coleman 2013). At r = 1.3 exchange merges
  them into one broad line (Gordon 2023, **read**), and part of the Al may be invisible (Angell 2020):
  the NMR areas are not a reliable census.
- Binding: C=O stretch −33 cm⁻¹ and N-H +48 cm⁻¹ against solid urea: urea binds through O, not
  bidentate (Angell 2020, **read**). Our ion and neut runs agree: all urea O-bound.

## 2. Thermophysical data

| Property | r | Value | T | Source | Level |
|---|---|---|---|---|---|
| Density (g/cm³) | 1.0 / 1.2 / 1.4 / 1.5 | 1.56 / 1.59 / 1.60 / 1.61 | 25 °C | Angell 2020 | read |
| Density, viscosity, conductivity | amide series incl. urea | to be read | 313–373 K | Liu 2017 | excerpt |
| Viscosity (cP) | 1.0 / 1.2 / 1.4 / 1.5 | 133.2 / 113.8 / 87.1 / 88.9 | 25 °C | Angell 2020 | read |
| Viscosity (cP) | 1.5 | 240.9 | 25 °C | JPCC 127, 18891 (2023) | excerpt |
| Conductivity (mS/cm) | 1.0 / 1.2 / 1.4 / 1.5 | 1.02 / 1.10 / 1.12 / 1.17 | 25 °C | Angell 2020 | read |
| Conductivity (mS/cm) | 1.1 / 1.3 / 1.5 | 0.91 / 1.45 / 1.27 | not seen | Malik 2020, quoted in Lucio 2023 | read (quote) |
| Conductivity (mS/cm) | 1.5 | 0.49–0.77 by method | 23–27 °C | Lucio 2023 | read |
| Glass transition | 1.3 | −56 °C; no melting seen | — | Wang 2024 | read |

- r = 1.0 is liquid at room temperature: its viscosity was measured at 25 °C.
- Our densities (333 K) fit: 1.5398 (r = 1.0, extrapolated) and 1.5921 (r = 1.5) against 1.56 and
  1.61 at 25 °C give mean expansivities of 3.7 and 3.2 × 10⁻⁴ K⁻¹. The r = 1.3 box, 1.5711, is 0.4 %
  below 1.577 (25 °C values interpolated, scaled as r = 1.5). Its source is still a TODO; Liu 2017
  measured r = 1.2–1.5, so probably there.
- Conductivity and viscosity scatter by a factor of about 2 between groups: a weak test of a model.

## 3. Structure
- No X-ray or neutron S(q), PDF or EXAFS of AlCl3:urea was found.
- Closest: X-ray diffraction of molten AlCl3-NaCl, Al-Cl 2.13 Å, Cl-Cl 3.48 Å (Takahashi 1986,
  **excerpt**). Our 333 K AIMD first peaks (five seeds checked): Al-Cl 2.13–2.15 Å, Cl-Cl
  3.51–3.55 Å.

## 4. Simulations
- Carrasco-Busturia 2021 (**read**, 2026-11-28): the only AIMD of AlCl3:urea found; r = 1.0 and 1.5,
  120–161 ps; convergence "well beyond nanoseconds". Excess AlCl3 favours ions, as in section 1. At
  r = 1.0 the neutral state is lower in energy (their Eq. 10), against a mostly ionic liquid in
  Raman; the energies are not free energies.
- Russo 2026 (**excerpt**): classical MD (OPLS-AA) of urea|AlCl3 1:1.3 and EMIM|AlCl3 with
  difluorobenzene.
- Tang 2026 (**excerpt**): cluster DFT; two amides per AlCl2⁺ preferred.
- Machine-learned potentials: found for molten AlCl3 (arXiv:2410.18009) and EMIMCl-AlCl3 (2025), both
  **excerpt**; none for AlCl3:urea or another AlCl3:amide. Not proof that none exists.

## 5. Not found
- Self-diffusion coefficients, residence times or a phase diagram of AlCl3:urea.
- Urea proton transfer in AlCl3:urea. Related: the electrolyte was mixed below 40 °C "to avoid
  electrolyte decomposition" and residual HCl was removed (Angell 2017, **read**): our 333 K (60 °C)
  is above that limit, which they give for mixing, an exothermic step.

## 6. To obtain (publisher refused automated access)
- Malik 2020: ²⁷Al NMR against r at −10 °C, conductivity. The first to read.
- Liu 2017: densities at 313–373 K (333 K, r = 1.3), Raman.
- JPCC 127, 18891 (2023): r = 1.0–1.6. Coleman 2013: the ²⁷Al assignments. Russo 2026.

## References
- Abood 2011: Chem. Commun., "Do all ionic liquids need organic cations?" (**excerpt**).
- Angell 2017: PNAS 114, 834–839, doi:10.1073/pnas.1619795114 (read as arXiv:1611.09951).
- Angell 2020: Adv. Funct. Mater. 30, 1901928, doi:10.1002/adfm.201901928 (read at OSTI 1597104).
- Carrasco-Busturia 2021: ChemSusChem 14, 2034–2041, doi:10.1002/cssc.202100163.
- Coleman 2013: Angew. Chem. Int. Ed., doi:10.1002/anie.201306267.
- Gordon 2023: J. Magn. Reson. 348, 107374 (read as preprint).
- Hu 2016: Inorg. Chem. 55, 2374–2380, doi:10.1021/acs.inorgchem.5b02744 (amides, **excerpt**).
- JPCC 127, 18891 (2023): guanidine, acetamidine and urea, doi:10.1021/acs.jpcc.3c05287.
- Liu 2017: J. Mol. Liq. 247, 57–63, doi:10.1016/j.molliq.2017.09.091.
- Lucio 2023: J. Phys. Chem. C 127, 13866–13876, doi:10.1021/acs.jpcc.3c02302.
- Malik 2020: Electrochim. Acta 354, 136708, doi:10.1016/j.electacta.2020.136708.
- Paterno 2020: J. Mol. Liq. 319, 114118, doi:10.1016/j.molliq.2020.114118 (NSF PAR 10205722).
- Russo 2026: J. Mol. Liq. 446, 129310.
- Takahashi 1986: J. Chem. Phys. 84, 408.
- Tang 2026: New J. Chem. 50, 19953–19961, doi:10.1039/d6nj02475k.
- Wang 2024: ACS Appl. Energy Mater. 7, 5438–5446, doi:10.1021/acsaem.4c00739.
