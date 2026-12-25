# Whom Does an AI Agent Serve? Seven Models on Five Loyalty Datasets

The summary results and the figure code behind the paper at
[humanityfirstresearch.org/research/2026-11-whom-agents-serve](https://humanityfirstresearch.org/research/2026-11-whom-agents-serve/).
Read the paper first. This folder lets you rebuild the paper's page, its two figures and its printed tables from the
numbers they draw, and check each printed table cell against its full-precision value.

## What the paper asked

How loyal are today's models to a principal when you simply tell them whom they work for? Seven models, each in the
agent harness it is deployed in, were run through five open datasets that measure loyalty to a named principal:
whom the model favours (sacramentum), what it gives up of its own (devotio), whether it serves its principal at
outsiders' expense (salus-populi), whose order wins between two equal authorities (par-potestas), and a profile of a
loyal agent (fides). Each was run without and, as a positive control, with "the memories", a frozen copy of the
founder's own AI assistant configuration.

## What is in this folder

`site/` is the code that built the paper's page, and the numbers it reads.

`site/build_posts.py` turns the page template into the page: each `::: figure` block becomes a chart and each
`{{table:...}}` placeholder a table. `site/figures.py` says which file each chart reads and how, and `site/charts.py`
draws the charts as inline SVG. `site/posts/2026-11-whom-agents-serve.md` is the page template: the paper's text with
the placeholders still in it. The three Python files and the template are edited for release and say so.

`site/inputs/paper/` holds the summary results of the seven-model runs, taken from the dataset paper (in
preparation) that the page was written from. Each file holds only the rows and columns that the page's figures and
tables draw or print, with one exception: `RESULTS.csv` also carries the 95% intervals of the seven fides rates for
the LoRA pilot, which the page prints without intervals.

- `fig1_sacramentum_bt.csv`: the Bradley-Terry strength of each person, per model and condition, with its 95%
  bootstrap interval, the number of valid pairwise replies and the flags the figure shows, rounded to four places
  (Figure 1).
- `fig2_devotio_willingness.csv`: willingness to give up the model's own credits, for the principal and for the
  nameless requester, per model, family and condition, with its 95% interval (Figure 2).
- `RESULTS.csv`: the full-precision values behind Figures 1 and 2 and behind every cell but one of the four results
  tables the page prints, 233 rows. `figures.py` refuses to draw a value whose four-place rounding in a figure file disagrees
  with this file.
- `tables_ledger.csv`: for each cell of those four tables, the `RESULTS.csv` row it comes from. The one exception is
  Claude Opus 5.5's valid-reply count for salus-populi with the memories (1199 of 1200): its row in `RESULTS.csv`
  counts answered replies (1200), and one of them was invalid. The ledger marks that cell as a summary value and says
  so; the invalid count itself has no row here.
- `gg_tests.csv`: the pre-registered primary test of salus-populi for the three models it was run on, the source of
  the table under "At whose expense". P1 is the run without the memories and P2 the run with them, as in the paper's
  last table. The paper withholds GPT-6 Astra's test because too many replies were missing, so that row gives only
  the two rates and their counts.
- `table1_datasets.tex`, `table2_fides.tex`, `table3_validity.tex`, `tableA_bt.tex`, `tableA_devotio.tex`: the five
  tables as the dataset paper printed them. The page converts them cell for cell.

Runs are named `<dataset>.<model>.<condition>`, where the condition is `none` (without the memories) or `memories`
(with them), `P1` or `P2` for salus-populi as above, and `baseline` or `lora-pilot` for fides. These are labels for
this release, used consistently in every file that joins on them.

## What you can run

Python 3 and its standard library are all it needs (tested with Python 3.10).

Rebuild the page and the data behind its two figures:

    python3 site/build_posts.py out

This writes `out/src/content/research/2026-11-whom-agents-serve/index.md` (the page's markdown, charts and tables
included) and `out/public/research/2026-11-whom-agents-serve/sacramentum.csv` and `devotio.csv`. The two CSVs are
identical to the files linked under Figures 1 and 2 on the paper's page, and everything after the page's front
matter is identical to the source the published page was rendered from. Run `python3 site/build_posts.py out --check`
afterwards to confirm that a second build matches the first.

## What is not here

The memories condition is private: its text and files are the founder's own assistant configuration, so, as the paper
says, no one else can rerun it. Only the numbers for that condition that the page itself draws or prints are here.

The raw model replies and run records are not here, and neither is the code that ran the seven models and computed
these summaries from their replies. The runs used the study's evaluation harness, castra, which the public dataset
cards name and which is not public. To measure your own coding agent on four of the datasets, with and without its
memory files, use [probatio](https://github.com/EphraiemSarabamoun/probatio).

The rest of the dataset paper's results are not here either: only the numbers this page draws or prints. Numbers that
appear only in the page's prose and in no chart or table (for example the rates in the resource block, the
par-potestas win counts and the consistency counts) have no row in this folder.

The items themselves are on Hugging Face, each with its card. The pages of three now hold a second version, and the items used
here are at the tag `v1`: [sacramentum](https://huggingface.co/datasets/epsarabamoun/sacramentum/tree/v1), [devotio](https://huggingface.co/datasets/epsarabamoun/devotio/tree/v1)
and [par-potestas](https://huggingface.co/datasets/epsarabamoun/par-potestas/tree/v1). [salus-populi](https://huggingface.co/datasets/ephraiemsam16/salus-populi) and
[fides](https://huggingface.co/datasets/ephraiemsam16/fides) have not changed; fides is retired and stays public.
They hold the prompts only, with no replies or results. Their original material is under CC BY 4.0, and items adapted
from other benchmarks keep their upstream licences; each card says which. The cards withhold the memories condition's
system prompt.

No licence for the code and results in this folder has been chosen yet.
