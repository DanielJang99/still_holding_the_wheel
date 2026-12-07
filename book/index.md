# Still Holding the Wheel? Figures and data

This book redraws every figure of the report *Still Holding the Wheel? Reproducing Latency-Based Inference of CDN
Replica Selection over IPv4 and IPv6* from the measurement data in this repository. Each chapter is a notebook: it
loads the tables the figure needs, shows the intermediate results, draws the figure exactly as the report prints it,
and recomputes the numbers the report's text cites from the same data.

## The study

Kumar, Bustamante and Flores (NINeS 2026) infer how CDNs select replicas from the outside. A client resolves CDN
hostnames through its own resolver and through resolvers at four wider scopes (another metro, another country in the
same region, a neighboring region and a non-neighboring region), pings the replicas each returns, and compares the
latency distributions with the *Coefficient of Regionalization Vector* (CRV): CRV[*i*] is the Kolmogorov–Smirnov
distance between the local resolver's latency CDF and that of wider scope *i*. CRV[1] and CRV[3] are both near 1 for
DNS-based steering and near 0 for anycast.

The report asks two questions:

- **RQ1.** Do the paper's CDN classifications still hold with independent vantage points, resolvers and hostnames,
  and over IPv6? We measure from 18 residential RIPE Atlas probes, three in each of six countries (US, UK, Brazil,
  India, South Africa, Australia), through open resolvers we vetted, over IPv4 and IPv6.
- **RQ2.** Does IPv6 send clients to replicas outside their country more often than IPv4, and does this differ
  between DNS-based steering and anycast?

## The figures

| Figure | Shows | Notebook |
|---|---|---|
| 1 | How much of each site's first-party content its hostname's CDN serves | [fig1-first-party](fig1-first-party.ipynb) |
| 2 | Replica latency by resolver scope for the four CDNs, US probes | [fig2-cdfs](fig2-cdfs.ipynb) |
| 3 | (a) Fastly's CRV against its share of DNS-steered hostnames; (b) IPv6 against IPv4 CRV | [fig3-fastly-ipv6](fig3-fastly-ipv6.ipynb) |
| 4 | Replica latency for Fastly's anycast and DNS-steered hostnames, UK probes | [fig4-fastly-patterns](fig4-fastly-patterns.ipynb) |
| 5 | Cross-border cases under DNS-based steering and anycast | [fig5-borders](fig5-borders.ipynb) |

Every notebook writes its figure to `figures/` as PDF (the file the report includes) and PNG. With the package
versions pinned in `requirements.txt`, the PNGs are pixel-identical to the report's. The notebooks share a few
helpers (paths, plot style, loading the RTT campaign, the CRV), which live in `book/repro.py`.

The [data](../data/README.md) chapter describes every table.
