# One Extra Seat Is Not Enough: Capacity Expansion in Matching Markets with Couples

Tohid Atashbar. Version v1.0, 11 December 2026. Not yet peer reviewed.

Archived on Zenodo: https://doi.org/10.5281/zenodo.25105015 (all versions). Version 1.0: https://doi.org/10.5281/zenodo.25105016 .

## What this is

A paper (`paper/extra_seat.pdf`, with its LaTeX source `paper/extra_seat.tex`) and the programs that check its
two examples, Proposition 1 and the computation in the proof of Theorem 3, with their saved outputs.

- `paper/`: the paper and its source.
- `code/`: two JavaScript programs (run with Node.js), six Python programs, the data file `instances.json` and
  `README.md`, which describes every program.
- `code/outputs/`: the saved output of each program.

## The question

In a hospital-resident market with couples a stable matching need not exist. Nguyen and Vohra (2018) showed
that stability can always be restored if each hospital may gain or lose at most two positions and total capacity
rises by at most four, and left open whether a change of one position per hospital is enough. Wu, Xu and Biró
(arXiv:2610.32793, version 1, October 2026) state two questions as open for the BIS notion of stability, with no
constraint on the total change: whether a change of at most one position per hospital in either direction
suffices (the question that goes back to Nguyen and Vohra), and whether adding at most one position per
hospital, with no cuts, suffices.

## What is in the paper

1. Theorem 1. A market with two hospitals and three couples, no singles and two options per couple, with
   baseline quotas (2,2), has no BIS-stable matching at any of the capacity vectors (2,2), (2,3), (3,2), (3,3).
   So one added position per hospital does not guarantee stability. Two added positions suffice for this market.
2. Theorem 2. The failure persists when every option sends the two spouses to two different hospitals and the two
   options of each couple use disjoint sets of hospitals: four hospitals, four couples, no singles, baseline
   (1,1,1,1), no BIS-stable matching at any capacity vector in {1,2}^4. Adding high-priority local singles carries
   the example to every positive baseline on four hospitals. This example uses no same-hospital blocking rule, so
   it also fails under the MM, KPR and NV notions of stability.
3. Proposition 1. On that domain, with no singles and at most three couples, one added position per hospital
   always suffices; so four couples are needed for Theorem 2 when there are no singles.
4. Theorem 3. In every market with at most four hospitals and arbitrary strict preferences, a BIS-stable matching
   exists after each quota is changed by at most one, up or down, with no constraint on the total change. The proof
   reduces the rounding of a dominating fractional assignment to a finite rounding property (Lemma 1), proves it
   by hand for two hospitals (Lemma 2) and checks it for three and four hospitals by an exhaustive census in exact
   integer arithmetic (Table 1).
5. Corollary. For markets with at most four hospitals, the sharp uniform bound for expansion only is two added
   positions per hospital.

## What is known and is used as such

- Scarf's lemma (Scarf, 1967) and the dominating fractional assignment of Nguyen and Vohra (2018), with the hospital
  orders as in Wu, Xu and Biró (Appendix B.1). Lemma 1 uses these; only the rounding step is new.
- The theorem of Nguyen and Vohra (each quota changed by at most two), which also yields BIS stability (Wu, Xu and
  Biró, Section 4). It gives the general upper bound of four added positions per hospital.
- The BIS notion of stability (Biró, Irving and Schlotter, 2011), as stated in Definition 3.1 of Wu, Xu and Biró.
- The unit expansion theorem of Wu, Xu and Biró and the signed unit result of Csáji, Manlove, McBride and Trimble
  (2026, for MM stability) both assume sub-responsive and sub-complete preferences. The disjoint example of
  Theorem 2 is sub-responsive but not sub-complete.

## Limits

- The negative results are for the BIS notion of stability as defined in Section 3 of the paper. Under the MM and
  KPR rules the market of Theorem 1 has a stable matching at its baseline (2,2); the market of Theorem 2 has none
  under all four rules.
- Theorem 3 covers at most four hospitals and rests on an exhaustive computation. For five or more hospitals the
  question whether a change of at most one position per hospital in either direction suffices stays open; the
  general bounds for expansion only are two and four added positions per hospital.
- Proposition 1 needs every option to use two different hospitals; markets in which an option places both
  spouses at one hospital are not covered.
- The upper bound does not come with a polynomial-time algorithm.
- The checks share the limits of AI-assisted checking. The results have not yet been peer reviewed.

## How to check

The JavaScript programs need Node.js 18 or later; the Python programs need Python 3 and use only the standard
library. All arithmetic is exact. `code/README.md` gives the statements that each program supports and the output
that it prints. Run every command from the folder `code/`:

- `node check_examples_bis.cjs` (0.5 s): Theorems 1 and 2 and the four stable assignments named in the paper.
- `python3 check_disjoint_example.py` (0.6 s): a separate program for the example of Theorem 2.
- `python3 check_examples_exhaustive.py instances.json` (1 s): a separately written check of both examples, the
  minimum expansion, the signed unit repairs and the other blocking conventions.
- `python3 check_disjoint_baselines.py` (10 s): Theorem 2 at other positive baselines.
- `python3 check_disjoint_three_couples.py` (68 s with 12 worker processes): Proposition 1.
- `node check_support_rounding.cjs` (about 2 minutes): the census of Table 1.
- `python3 check_support_rounding_exact.py 1 2 3` (3 s) and `python3 check_support_rounding_exact.py 4 --jobs=12`
  (9 minutes with 12 worker processes): the same census, written separately.
- `python3 check_signed_unit_random.py 60000 1` (22 minutes): a random test of Theorem 3 (a search, not a proof).

The saved outputs are in `code/outputs/`.

## How to build the paper

Run `pdflatex extra_seat.tex` three times in `paper/`. The reference list is written out in the source, so no
bibliography program is needed.

## How this work was carried out

The modeling work in this paper was carried out by the author with the use of two AI systems, Astra 6.2 (OpenAI)
and Claude Fable 5.2 (Anthropic), inside his own AI modeling tool, Economic Modeling Studio ("The Studio"),
https://github.com/tatashbar/Economic-Modeling-Studio, under the author's direction and step-by-step guidance;
see the section of that name in the paper. The counterexamples, the rounding argument and the proofs were
obtained mainly with Astra 6.2; Claude Fable 5.2 was used for independent checks and corrections. The author has read the statements of the results and followed the overall structure of the proofs, but has not checked every argument line by line. The line-by-line verification was delegated to a second AI system, Claude Fable 5.2, which checked the arguments separately and corrected them where needed. The author is
responsible for the content and for any errors.

The views expressed are those of the author and do not necessarily represent the views of the IMF, its Executive
Board, or IMF management.

## Licence

Paper, saved outputs and text: CC BY 4.0. Programs: MIT License. See `LICENSE`.

> This repository is part of my **experiments** with [my AI Studio](https://github.com/tatashbar/Economic-Modeling-Studio), using different AI models ([summary of all repositories](https://github.com/tatashbar/tatashbar/blob/main/REPOSITORIES.md)). I choose each problem, suggest how to attack it, and guide the work step by step. I follow the main reasoning, and accept it, reject it, or suggest another way. I usually do not read every line of the texts or the code, except in specific cases. So if you ask me later about a specific line, I will most probably need to go back and read it to refresh my memory. Any errors are mine. The results are not yet peer reviewed.
