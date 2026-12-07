"""Shared code for the notebooks that redraw the report's figures.

Each notebook imports from here the paths, the report's plot style and palette, and the steps several figures share:
loading the RTT campaign, joining answers to their RTTs, empirical CDFs and the CRV. Figure-specific steps stay in
the notebooks.

The code follows report/make_figures.py in the project repository; with the pinned package versions in
requirements.txt, it writes the same figure files the report includes.
"""

import ipaddress
from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from IPython.display import Image, display
from scipy.stats import ks_2samp

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
FIGURES = ROOT / "figures"

COUNTRIES = ["US", "GB", "BR", "IN", "ZA", "AU"]

# The client's own resolver (the baseline) and the four wider scopes; CRV[i] compares the baseline with WIDER[i].
SCOPES = ["baseline", "other_metro", "same_region", "neighboring_region", "non_neighboring_region"]
WIDER = SCOPES[1:]
SCOPE_LABEL = {"baseline": "Local", "other_metro": "Other metro", "same_region": "Same region",
               "neighboring_region": "Neighboring region", "non_neighboring_region": "Non-neighboring"}

INK, MUTED, GRID = "#0b0b0b", "#6b6a66", "#e1e0d9"
SCOPE_COLOR = {"baseline": INK, "other_metro": "#2a78d6", "same_region": "#eb6834",
               "neighboring_region": "#1baf7a", "non_neighboring_region": "#c98a00"}
CDN_COLOR = {"Akamai": "#2a78d6", "CloudFront": "#eb6834", "Cloudflare": "#1baf7a", "Fastly": "#c98a00"}
FAMILY_COLOR = {4: "#2a78d6", 6: "#eb6834"}
ABROAD_COLOR = "#c0284b"

STYLE = {
    "font.size": 7, "axes.titlesize": 7.5, "axes.labelsize": 7, "legend.fontsize": 6.5,
    "xtick.labelsize": 6.5, "ytick.labelsize": 6.5, "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.5, "lines.linewidth": 1.2,
    "pdf.fonttype": 42, "ps.fonttype": 42, "legend.frameon": False, "axes.titleweight": "bold",
}


def use_report_style():
    """Matplotlib's defaults plus the report's style, so that settings from Jupyter's inline backend (such as a
    transparent figure background) do not reach the saved files."""
    mpl.rcdefaults()
    plt.rcParams.update(STYLE)


def save(fig, name, width=None):
    """Write `fig` to figures/<name>.pdf and .png, as the report's figures, and show the PNG."""
    FIGURES.mkdir(parents=True, exist_ok=True)
    fig.savefig(FIGURES / f"{name}.pdf", bbox_inches="tight")
    fig.savefig(FIGURES / f"{name}.png", bbox_inches="tight", dpi=200)
    plt.close(fig)
    display(Image(filename=str(FIGURES / f"{name}.png"), width=width))


def country_name(cc):
    """Country codes as the report prints them (GB is "UK")."""
    return "UK" if cc == "GB" else cc


# Empirical CDFs.

def ecdf(values):
    x = np.sort(np.asarray(values, dtype=float))
    return x, np.arange(1, len(x) + 1) / len(x)


def trimmed_ecdf(values, lo=0.05, hi=0.95):
    """The part of the ECDF between its `lo` and `hi` quantiles; the CDF is computed over all values."""
    x, y = ecdf(values)
    keep = (y >= lo) & (y <= hi)
    return x[keep], y[keep]


def percentile_xlim(ax, frames, pad=0.05):
    """Limit `ax` to the span of every curve's 5th to 95th percentile."""
    ends = np.array([np.quantile(v, [0.05, 0.95]) for v in frames if len(v)])
    lo, hi = ends[:, 0].min(), ends[:, 1].max()
    ax.set_xlim(max(0, lo - pad * (hi - lo)), hi + pad * (hi - lo))


# The CRV.

def crv_rows(samples, keys, min_samples):
    """CRV[0] to CRV[3] per group of `keys`: the KS distance between the RTTs of the baseline's replicas and those of
    each wider scope's. An entry is NaN when either side has fewer than `min_samples` RTTs."""
    rows = []
    for k, g in samples.groupby(keys):
        b = g[g.scope == "baseline"].rtt.dropna()
        row = dict(zip(keys, k if isinstance(k, tuple) else (k,)))
        for i, scope in enumerate(WIDER):
            s = g[g.scope == scope].rtt.dropna()
            ok = len(b) >= min_samples and len(s) >= min_samples
            row[f"CRV[{i}]"] = ks_2samp(b, s, method="asymp").statistic if ok else np.nan
        rows.append(row)
    return pd.DataFrame(rows)


# The RTT campaign: DNS answers at every scope, joined to the RTT of the replica each answer names.

SLOT_COLS = ["country", "probe_id", "scope", "resolver_ip"]
COLS = ["country", "probe_id", "scope", "hostname", "rdtype", "cdn", "address"]


def usable(df):
    """Answers that resolved and whose CDN matches the hostname's label, with each answer's lowest address (the one
    that stands for the answer)."""
    return df[(df.status == "ok") & (df.consistent)].assign(address=lambda d: d.addresses.str.split().str[0])


def load_campaign():
    """The tables the CRV figures share.

    Returns the hostname sample; the baseline answers (each probe's own resolver, first resolver only); the wider
    scopes' resolver slots and answers; the ping destinations; and each destination's RTT, the median over ping
    rounds of each round's minimum of three pings.
    """
    sample = pd.read_csv(DATA / "sample/hostnames.csv")
    baseline = pd.read_csv(DATA / "baseline/answers.csv", dtype={"probe_id": str})
    baseline = baseline[baseline.order == 1]
    slots = pd.read_csv(DATA / "resolutions/slots.csv", dtype={"probe_id": str})
    wide = pd.read_csv(DATA / "resolutions/answers.csv")
    targets = pd.read_csv(DATA / "campaign/targets.csv", dtype={"probe_id": str})
    pings = pd.read_csv(DATA / "campaign/pings.csv", dtype={"probe_id": str})
    rtt = (pings.dropna(subset=["min_rtt"]).groupby(["probe_id", "dst"]).min_rtt.median()
           .rename("rtt").reset_index().rename(columns={"dst": "measured_address"}))
    return sample, baseline, slots, wide, targets, rtt


def with_rtt(answers, targets, rtt):
    """Attach to each answer the RTT of the destination measured for its address (one per /24 or /48)."""
    return (answers.merge(targets[["probe_id", "address", "measured_address"]], on=["probe_id", "address"])
            .merge(rtt, on=["probe_id", "measured_address"], how="left"))


def scoped_answers(slots, wide):
    """The wider scopes' usable answers, one row per probe, scope and answer."""
    return usable(slots.dropna(subset=["resolver_ip"])[SLOT_COLS].merge(wide, on="resolver_ip"))


# Fastly (Figures 3a and 4).

def fastly_answers(sample, baseline, slots, wide, targets, rtt):
    """Fastly's CRV-sample IPv4 answers at every scope, with RTTs, and each probe-hostname pair's pattern.

    A probe-hostname pair is "anycast" when the answers of all five scopes fall in one /24, and "DNS-steered" when
    the /24 changes with the resolver. Pairs without an answer at every scope are left unclassified.
    """
    cols = ["country", "probe_id", "scope", "hostname", "addresses"]
    fastly = lambda df: df[(df.status == "ok") & (df.consistent) & (df.rdtype == "A") & (df.cdn == "Fastly")]
    ans = pd.concat([fastly(baseline).assign(scope="baseline")[cols],
                     fastly(slots.dropna(subset=["resolver_ip"])[SLOT_COLS].merge(wide, on="resolver_ip"))[cols]])
    ans = ans.merge(sample[(sample.cdn == "Fastly") & sample.crv][["country", "hostname"]], on=["country", "hostname"])
    ans["address"] = ans.addresses.str.split().str[0]
    ans["prefix"] = ans.address.map(lambda a: str(ipaddress.ip_network(f"{a}/24", strict=False)))
    ans = with_rtt(ans, targets, rtt)

    per = ans.groupby(["country", "probe_id", "hostname"]).agg(scopes=("scope", "nunique"),
                                                               prefixes=("prefix", "nunique"))
    per = per[per.scopes == len(SCOPES)].reset_index()
    per["pattern"] = np.where(per.prefixes > 1, "DNS-steered", "anycast")
    return ans, per


# Countries served per address family (Figure 5).

def in_country(df):
    """Share (%) of rows served from the client's country (`probe_country`), over IPv4 and over IPv6."""
    df = df[df.country_v4.notna() & df.country_v6.notna()]
    return pd.Series({f"v{af}": 100 * (df[f"country_v{af}"] == df.probe_country).mean() for af in (4, 6)})
