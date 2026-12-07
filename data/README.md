# Data

These are the tables the report's figures are drawn from: plain CSV files, comma-separated, with a header row. They
are the processed outputs of the measurement pipeline (RIPE Atlas DNS and ping measurements, open-resolver
lookups, a page crawl and VPN measurements), kept as the pipeline wrote them, except for one redaction noted
under `anycast/vpn_pairs.csv`.

| File | Rows | Used by |
|---|---:|---|
| `sample/hostnames.csv` | 2,002 | Figures 2, 3, 4 |
| `baseline/answers.csv` | 18,698 | Figures 2, 3, 4 |
| `resolutions/slots.csv`, `resolutions/answers.csv` | 72; 8,336 | Figures 2, 3, 4 |
| `resolutions/footprint/slots.csv`, `answers.csv` | 72; 4,960 | Figure 3b |
| `campaign/targets.csv` | 24,758 | Figures 2, 3, 4 |
| `campaign/pings.csv` | 52,930 | Figures 2, 3, 4 |
| `pages/sites.csv` | 1,630 | Figure 1 |
| `replica_countries/pairs.csv` | 3,660 | Figure 5a |
| `anycast/pairs.csv` | 111,733 | Figure 5b |
| `anycast/vpn_pairs.csv` | 7,868 | Figure 5c |

## Conventions

- **Countries** are ISO 3166-1 alpha-2 codes. The six study countries are US, GB (the report writes "UK"), BR, IN, ZA
  and AU.
- **Probes** are RIPE Atlas probes, by ID: three per study country, 18 in all. `probe_id` is read as a string in the
  notebooks.
- **Scopes** name the resolver that produced an answer: `baseline` (the probe's own resolver, called *local* in the
  report), then `other_metro`, `same_region`, `neighboring_region` and `non_neighboring_region`, which give CRV[0] to
  CRV[3]. The foreign scope countries follow the original paper's Table 2:

  | Client | Same region | Neighboring region | Non-neighboring region |
  |---|---|---|---|
  | US | CA | BR | IN |
  | GB | SE | IN | AR |
  | BR | AR | CA | IN |
  | IN | PK | DE | AR |
  | ZA | KE (paper: ZW) | IN | AR |
  | AU | NZ | IN | AR |

- **CDNs** are `Akamai`, `CloudFront`, `Cloudflare` and `Fastly`.
- **Lists inside a cell** (addresses, CNAME chains, scopes) are separated by spaces.
- **Times** are UTC, in ISO 8601. RTTs and connection times are in milliseconds.
- `_v4` and `_v6` suffixes give the same field for IPv4 and for IPv6.

## The RTT campaign (Figures 2 to 4)

Each probe resolved the sampled hostnames through its own resolver (the baseline), the same hostnames were resolved
through open resolvers at four wider scopes, and each probe then pinged the replicas its five resolvers returned,
one address per /24 (/48 for IPv6), in eight rounds 12 hours apart (25 to 29 October 2026).

To get one RTT per answer, as the notebooks do: take each answer's lowest address, look up its `measured_address` in
`campaign/targets.csv`, and take the median over rounds of `min_rtt` for that probe and destination in
`campaign/pings.csv`.

### `sample/hostnames.csv`

The hostnames measured, per country: each top site's own hostname (CrUX top 1,000, September 2026), labeled with its
CDN.

| Column | Meaning |
|---|---|
| `country` | Study country whose top list includes the hostname. |
| `hostname` | The site's hostname. |
| `cdn` | Its CDN, by CNAME chain, published address ranges or origin AS. |
| `crv` | In the CRV sample: up to 100 hostnames per CDN and country, drawn with a fixed seed, and every Fastly hostname. |
| `footprint` | An Akamai, CloudFront or Fastly hostname with an AAAA record, used for the IPv6 CRV. |

### `baseline/answers.csv`

Each probe's own resolver's answers, from RIPE Atlas DNS measurements (25 to 28 October 2026). The figures use only
the probe's first resolver (`order` 1).

| Column | Meaning |
|---|---|
| `country`, `probe_id` | The probe. |
| `order` | Position of the resolver in the probe's resolver list; 1 is the one it tries first. |
| `local_resolver` | The resolver address the probe is configured with (often a home router, such as 192.168.1.1). |
| `hostname`, `label` | The hostname queried and its CDN label from the sample. |
| `rdtype` | `A` or `AAAA`. |
| `status` | `ok`, or why there is no answer (`error`, `noanswer`, `nxdomain`, `servfail`). |
| `cdn` | The CDN this answer's CNAME chain and addresses point to. |
| `consistent` | `cdn` equals `label`. Answers that are not consistent (multi-CDN sites) are left out of the figures. |
| `cname_chain` | The CNAME chain, in order. |
| `addresses` | The answer's addresses. |
| `msm` | RIPE Atlas measurement ID. |
| `resolved_at` | Time of the answer. |

### `resolutions/slots.csv` and `resolutions/answers.csv`

The wider scopes, IPv4 only (25 October 2026). Open resolvers were vetted (correct answers, no NXDOMAIN rewriting, no
EDNS Client Subnet, egress in the right place) and queried from one host. Since no resolver forwards the client's
subnet, a CDN sees only the resolver's egress.

`slots.csv` has one row per probe and wider scope:

| Column | Meaning |
|---|---|
| `country`, `probe_id` | The probe. |
| `scope`, `crv_index` | The scope, and the CRV entry it gives. |
| `resolver_ip` | The open resolver used. Join with `answers.csv` on it. |
| `resolver_country` | Country of the resolver's egress. |
| `rank` | 1 for the scope's primary resolver; 2 or 3 for a backup that replaced it during the run. |
| `checks_passed` | Rechecks passed before the run (two of three needed). |
| `queries`, `ok`, `consistent` | Queries sent, answered, and answered with the hostname's CDN. |
| `resolver_fail_rate` | Share of queries that failed. |
| `egress_start`, `egress_end` | The resolver's egress addresses at the start and end of the run, as Akamai's `whoami` service saw them. |

`answers.csv` has one row per resolver and hostname, with the same columns as `baseline/answers.csv` from
`hostname` to `resolved_at`, except `msm`. Every slot that uses a resolver shares its answers.

### `resolutions/footprint/`

The same two files for the IPv6 CRV (26 October 2026): A and AAAA records for the footprint hostnames, through the
same wider-scope resolvers.

### `campaign/targets.csv`

One row per probe and replica address: which destination's RTT stands for it.

| Column | Meaning |
|---|---|
| `country`, `probe_id` | The probe. |
| `family` | 4 or 6. |
| `address` | A replica address from one of the probe's answers. |
| `prefix` | Its /24 (IPv4) or /48 (IPv6). |
| `measured_address` | The one address of the prefix that the probe pinged. |
| `scopes` | The scopes whose answers included `address`. |
| `cdns` | The CDNs whose answers included it. |

### `campaign/pings.csv`

One row per ping round, probe and destination: three ICMP echo requests from RIPE Atlas.

| Column | Meaning |
|---|---|
| `round` | Ping round, 1 to 8. Destinations for the IPv6 CRV were added from round 3, Fastly's AAAA records from round 7. |
| `country`, `probe_id` | The probe. |
| `af` | Address family, 4 or 6. |
| `dst` | The destination (a `measured_address`). |
| `sent`, `rcvd` | Packets sent and replies received. |
| `min_rtt`, `avg_rtt`, `max_rtt` | RTT over the replies (ms); empty when none came back. |
| `ttl` | TTL of the replies. |
| `measured_at` | Time of the measurement. |
| `msm` | RIPE Atlas measurement ID. |

## The page crawl (Figure 1)

### `pages/sites.csv`

Each sampled site's home page, loaded once in headless Chrome from one US host (28 November 2026). A request is
first-party when its registrable domain (per the public suffix list) is the site's own or that of the page it
redirected to.

| Column | Meaning |
|---|---|
| `site` | The site's hostname. |
| `cdn` | The hostname's CDN, from the sample. |
| `outcome` | `ok`, `load_timeout` or `error`. |
| `main_status` | HTTP status of the main document. |
| `title` | The page title. |
| `blocked` | The crawler got a bot check or an HTTP error instead of the site. |
| `own_host_cdn` | The CDN that served most requests to the site's own hostname during the crawl. |
| `requests`, `bytes` | All answered requests, and the bytes transferred. |
| `requests_same_cdn`, `bytes_same_cdn` | Those served by the site's CDN (`cdn`). |
| `fp_requests`, `fp_bytes` | First-party requests and bytes. |
| `fp_requests_same_cdn`, `fp_bytes_same_cdn` | First-party requests and bytes served by the site's CDN. |

## Countries by address family (Figure 5)

### `replica_countries/pairs.csv`

One row per *replica pair*: the A and the AAAA replica that one probe's resolver returned for one hostname, for
Akamai, CloudFront and Fastly's DNS-steered hostnames, from each probe's local and other-metro resolvers. Each replica
is the lowest address of its answer, placed by the first of these that fits the probes' RTTs (at most 100 km per
ms): the site the CDN names in an HTTP response header, CloudFront's reverse DNS name, IPinfo's location (Akamai and
Fastly), or the RTT radius.

| Column | Meaning |
|---|---|
| `country`, `probe_id` | The probe (the client). |
| `scope` | `baseline` or `other_metro`. |
| `hostname`, `cdn` | The hostname and its CDN. |
| `relation` | `same country`, `different country` (the two replicas are in different countries), or `unknown` (one is unplaced). |
| `address_v*` | The replica address. |
| `country_v*`, `city_v*` | Where it was placed; empty when unplaced. |
| `method_v*` | How: `site header`, `reverse DNS`, `IPinfo`, `RTT radius` (no foreign town of 15,000 or more people within the radius, so the probe's country) or `unplaced`. |
| `km_v*` | Distance from the probe to the placed location (km). |
| `rtt_v*` | The probe's RTT to the replica (ms). |
| `resolved_at_v*` | Time of the answer. |

### `anycast/pairs.csv`

One row per probe and anycast service, for RIPE Atlas probes with results over both families: the site that
answers each family. Sites name themselves in DNS CHAOS TXT replies (`id.server` for Cloudflare's resolver at 1.1.1.1
and its IPv6 address, `hostname.bind` for the 13 root servers). Figure 5b uses the rows with `source` `snapshot`,
`service` `cloudflare`, `same_asn` true and `tunnel` false.

| Column | Meaning |
|---|---|
| `source`, `run` | `snapshot` (every dual-stack probe's latest public result, 28 November 2026), `history` (the selected probes' daily results, one `run` per day) or `oneoff` (one-off queries from the selected probes). |
| `probe_id`, `probe_country` | The probe. |
| `asn_v*` | The AS of the probe's address in each family. |
| `same_asn` | Both families leave through one AS. |
| `tunnel` | The probe is tagged `ipv6-tunnel`. |
| `service` | `cloudflare` (the resolver) or `a-root` to `m-root`. |
| `relation` | `same site`, `same metro`, `same country`, `different country`, `unknown` (a site could not be placed) or `no answer`. |
| `site_v*` | The site's code: an airport code for Cloudflare, the operator's own name for root instances. |
| `country_v*` | Where the site is. |
| `km_v*` | Distance from the probe to the site (km). |
| `rtt_v*` | RTT of the query (ms). |
| `results_v*`, `agree_v*` | Results read, and the share that named this site. |
| `answer_v*` | The raw CHAOS TXT answer, such as `ord12`. |
| `at_v*` | Time of the latest result. |

### `anycast/vpn_pairs.csv`

One row per VPN run and target: from 13 Mullvad VPN exits, the Cloudflare site serving each family. For each Cloudflare
hostname in the sample (`kind` `cdn`), `/cdn-cgi/trace` was fetched from its A and from its AAAA address, and the
`colo` field names the site. Figure 5c uses the `cdn` rows.

| Column | Meaning |
|---|---|
| `run`, `label` | The run and the exit it was made from. |
| `vantage_country`, `vantage_city` | Where the exit is. |
| `kind` | `cdn` (a hostname), `resolver_chaos` (`id.server` from 1.1.1.1), `resolver_trace` (the resolver's trace page) or `root_chaos` (a root server). |
| `service`, `target` | `cloudflare` or a root server; the hostname, `resolver`, or the root's letter. |
| `relation` | As in `anycast/pairs.csv`. |
| `site_v*`, `country_v*` | The serving site and its country. |
| `address_v*` | The address contacted. |
| `rtt_v*` | Time to connect (ms). |
| `client_ip_v*`, `client_loc_v*` | The client address and country Cloudflare's trace page reports. |
| `answer_v*` | The raw answer (`colo`, or the CHAOS TXT reply). |
| `error_v*` | Why there is no answer, if so. |

**Redaction.** The run labeled `us-chicago` was made from a home connection without a VPN, so its `client_ip_v4` and
`client_ip_v6` are left empty here. No figure uses this run.

## Sources

- **RIPE Atlas** ([atlas.ripe.net](https://atlas.ripe.net/)): the baseline DNS answers, the pings, and the CHAOS TXT
  results in `anycast/pairs.csv`, including public measurements of every probe.
- **Chrome UX Report** top lists, via [zakird/crux-top-lists](https://github.com/zakird/crux-top-lists): the
  hostnames.
- **public-dns.info**: the list the open resolvers were drawn from.
- **IPinfo**: resolver egress locations and some replica locations.
- **GeoNames** (cities15000, CC BY 4.0) and **OurAirports** (public domain): placing sites and replicas.
- **Cloudflare, AWS and Fastly** published address ranges, and Akamai's origin ASes: the CDN labels.
- **Mullvad VPN**: the 13 exits.
- **Mozilla public suffix list**: first-party requests.

The raw downloads and measurement results these tables come from, and the pipeline that builds them, are not part of
this repository.
