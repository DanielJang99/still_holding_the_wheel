# Still Holding the Wheel? Figures and data

Data and a [Jupyter Book](https://jupyterbook.org) that reproduce every figure of the report

> **Still Holding the Wheel? Reproducing Latency-Based Inference of CDN Replica Selection over IPv4 and IPv6**
> Daniel Jang, Northwestern University, 2026.

The report revisits Kumar, Bustamante and Flores, ["Who Holds the Steering Wheel? Opacity and Consolidation in CDN Replica Selection" (NINeS 2026)](https://2026.nines-conference.org/papers/p023-Kumar.pdf), which infers whether a CDN steers clients by DNS or by anycast from the latency of the replicas that resolvers at widening distances return. 

In this replication project, we ask whether the paper's CDN classifications still hold
with independent vantage points, resolvers and hostnames, and over IPv6 (RQ1), and whether IPv6 sends clients to replicas abroad more often than IPv4 under either mechanism (RQ2). The measurements were made from RIPE Atlas probes in six countries (US, UK, Brazil, India, South Africa, Australia), open DNS resolvers, a page crawl and 13 VPN exits, between October and December 2026.

## Contents

```
book/                         the Jupyter Book: one notebook per figure
  index.md                    introduction
  fig1-first-party.ipynb      Figure 1: first-party requests served by the hostname's CDN
  fig2-cdfs.ipynb             Figure 2: replica latency by resolver scope, US probes
  fig3-fastly-ipv6.ipynb      Figure 3: Fastly's CRV against its DNS-steered share; IPv6 against IPv4 CRV
  fig4-fastly-patterns.ipynb  Figure 4: Fastly's anycast and DNS-steered hostnames, UK probes
  fig5-borders.ipynb          Figure 5: cross-border cases under DNS-based steering and anycast
  repro.py                    helpers the notebooks share: paths, plot style, loading the campaign, the CRV
data/                         the measurement tables the figures are drawn from (39 MB of CSV)
  README.md                   what each table and column holds, and where it comes from
figures/                      the figures as the notebooks write them (PDF for the report, PNG)
myst.yml                      book configuration
requirements.txt              pinned Python packages
.github/workflows/book.yml    runs the notebooks and publishes the book with GitHub Pages
```

Each notebook loads the tables its figure needs, shows the intermediate results, draws the figure, and ends with a
table that sets the numbers the report's text cites beside the same numbers recomputed from the data.

## Reproducing the figures

You need Python 3.10 or newer.

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

Then either open the notebooks in `book/` with Jupyter and run them, or run them all from the command line:

```bash
jupyter nbconvert --to notebook --execute --inplace book/fig*.ipynb
```

Each notebook takes a few seconds and writes `figures/<name>.pdf` and `.png`. With the pinned package versions, the
PNGs are pixel-identical to the report's figures.

| Report | File |
|---|---|
| Figure 1 | `figures/fig_first_party.pdf` |
| Figure 2 | `figures/fig_cdfs.pdf` |
| Figure 3 | `figures/fig_fastly_ipv6.pdf` |
| Figure 4 | `figures/fig_fastly_patterns.pdf` |
| Figure 5 | `figures/fig_borders.pdf` |

## Building the book

The book is built with Jupyter Book 2, which also needs [Node.js](https://nodejs.org) 18 or newer (if none is
found, `jupyter book` offers to install one). From the repository root:

```bash
jupyter book start                        # live preview at http://localhost:3000
jupyter book build --html --execute       # static site in _build/html, running every notebook first
```

Without `--execute`, the book shows the outputs saved in the notebooks.

The workflow in `.github/workflows/book.yml` builds the book on every push to `main` and publishes it with GitHub
Pages. To turn it on, set **Settings → Pages → Build and deployment → Source** to **GitHub Actions**.

## Data

[`data/README.md`](data/README.md) describes every table, its columns and its sources. In short:

| Files | What they hold | Figures |
|---|---|---|
| `sample/`, `baseline/`, `resolutions/`, `campaign/` | The RTT campaign: the hostnames, the DNS answers of each probe's own resolver and of open resolvers at four wider scopes, and eight rounds of pings from 18 RIPE Atlas probes to the replicas returned | 2, 3, 4 |
| `pages/` | Per-site request counts from a crawl of 1,630 home pages | 1 |
| `replica_countries/` | Where each IPv4 and IPv6 replica returned by the probes' resolvers is located | 5a |
| `anycast/` | Which Cloudflare (and root server) site answers each RIPE Atlas probe and each VPN exit, per address family | 5b, 5c |

The tables are the processed outputs of the measurement pipeline. The raw measurement results and the scripts that
collect and process them are not included here. One change was made for publication: the client IP addresses of the
one VPN run made from a home connection without a VPN are removed (see `data/README.md`); no figure uses that run.
