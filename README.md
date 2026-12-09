# Reproduction of MinMaxCache — ATDM Project 2

Jonathan Lam Kam Cheung | University of Ottawa | December 2026

## Objective

Partial reproduction of Figure 11(b) (MNF on PostgreSQL) from S. Maroulis, V. Stamatopoulos, G. Papastefanatos and M. Terrovitis, *Visualization-aware Time Series Min-Max Caching with Error Bound Guarantees*, PVLDB 17(8), 2091–2103, 2024. [Paper](https://doi.org/10.14778/3659437.3659460) | [Original implementation](https://github.com/athenarc/MinMaxCache) | [Commit used](https://github.com/athenarc/MinMaxCache/tree/aee250c1c81b3a14950629a12c38e06d28b2eef4).

The reproduction uses the authors' MinMaxCache implementation and an adapted Java runner calling their existing PostgreSQL M4 functionality. RawCache and OM3 were not reproduced.

## Recorded results

| Method | Records | Queries | Total time (s) | Mean (s) |
|---|---:|---:|---:|---:|
| MinMaxCache (pilot) | 400,000 | 50 | 54.2495 | 1.0850 |
| MinMaxCache | 20,000,000 | 50 | 134.2015 | 2.6840 |
| M4 (adapted runner) | 20,000,000 | 50 | 843.5880 | 16.8718 |

Observed total-time ratio: 6.29× (84.09% lower measured time). MinMaxCache was faster in 49/50 matched queries. The full-scale runs match query ID, start/end epoch milliseconds and width. M4 measures retrieval and iterator consumption, whereas MinMaxCache includes additional processing stages; this is not an identical end-to-end timing protocol. Both methods ran once; database cache state and original query sequence were not controlled/verified. The pilot workload differs from the full-scale workload. These results are consistent with the paper's general performance trend, not proof of exact numerical reproduction.

![Matched per-query latency](figures/mnf_20m_comparison_latency.png)

![Total execution time](figures/mnf_20m_comparison_total.png)

## Environment

Windows 11 x64; Dell G16 7630, Intel Core i9-13900HX (24 cores, 32 threads), 31.69 GiB RAM; Temurin Java 11.0.33.1; Maven 3.9.16; PostgreSQL 15.20 client; Git 2.56.1.windows.2; Python 3.12.10; pip 25.0.1. Local database and Java client; Java heap limit 4 GiB. The original paper used a separate Ubuntu database server and MacBook client.

## Directory layout and setup

Use PowerShell. The upstream checkout and dataset files are siblings of this repository:

```text
ATDM_Project2/
  MinMaxCache/                       # upstream checkout
  datasets/real/manufacturing.csv
  datasets/real_exp/manufacturing.csv
  ATDM-Project2-MinMaxCache/          # this repository
```

From `ATDM_Project2`:

```powershell
git clone https://github.com/athenarc/MinMaxCache.git
Set-Location MinMaxCache
git checkout aee250c1c81b3a14950629a12c38e06d28b2eef4
Set-Location ..
```

Download data using [data/README.md](data/README.md). Create a fresh database (skip creation if already present):

```powershell
psql -h localhost -p 5432 -U postgres -d postgres -c "CREATE DATABASE minmaxcache;"
psql -h localhost -p 5432 -U postgres -d minmaxcache -v ON_ERROR_STOP=1 -f ATDM-Project2-MinMaxCache/sql/01_import_original.sql
psql -h localhost -p 5432 -U postgres -d minmaxcache -v ON_ERROR_STOP=1 -f ATDM-Project2-MinMaxCache/sql/02_import_expanded.sql
```

These scripts reconstruct the manually executed SQL, retain the staging tables, and stop if tables already exist. They have not been executed as scripts in this environment. For the actual experiment, both imports, transforms and indexes were executed successfully interactively. Do not rerun imports against the existing experiment tables.

Generate input file checksums from the repository root (PowerShell):

```powershell
Get-FileHash ..\datasets\real\manufacturing.csv -Algorithm SHA256 | ForEach-Object { "$($_.Hash)  real/manufacturing.csv" } | Set-Content -Encoding ascii data/checksums.txt
Get-FileHash ..\datasets\real_exp\manufacturing.csv -Algorithm SHA256 | ForEach-Object { "$($_.Hash)  real_exp/manufacturing.csv" } | Add-Content -Encoding ascii data/checksums.txt
```

## Build and configure upstream

In the upstream `MinMaxCache` checkout, edit `src/main/resources/application.properties` locally with your own database credentials:

```properties
postgres.url=jdbc:postgresql://localhost:5432/minmaxcache
postgres.username=postgres
postgres.password=YOUR_LOCAL_PASSWORD
```

Never commit this file, a JAR containing it, or raw logs. The upstream runner logs configuration properties, including secrets. Keep logs local and redact evidence before sharing. Change any exposed credentials. Run `mvn clean package` and `java -jar target/experiments.jar --help`.

## Run MinMaxCache

From the upstream checkout, use the parameters below. The pilot uses `manufacturing`; the full-scale run uses `manufacturing_exp`. New runs may generate different query intervals; the recorded full-scale intervals are preserved in `results/mnf_20m_workload.csv`. This CSV is a workload record, not a verified input format for the upstream `-queries` argument.

```powershell
$dataset = 'manufacturing_exp'
$out = 'results_local/mnf_20m/minmax'
New-Item -ItemType Directory -Force $out | Out-Null
java -Xmx4g -jar target/experiments.jar `
    -type postgres -mode minMax -schema public -table $dataset `
    -timeCol ts -valueCol value -idCol measure -measures 0 `
    -seqCount 50 -measureChange 0 -zoomFactor 2 -viewport 1000,500 `
    -runs 1 -minShift 0.1 -maxShift 0.5 -a 0.95 -q 0.1 -p 0.5 `
    -agg 4 -timeFormat "yyyy-MM-dd[ HH:mm:ss.SSS]" -out $out
```

For the pilot, set `$dataset = 'manufacturing'` and `$out = 'results_local/mnf_400k/minmax'` instead. Archive each new successful `results.csv` under a new name rather than overwriting the recorded results. The internal measurement index is 0 even though the database label is `2`. The viewport and heap size were reproduction choices; original variable selection and exact workload are not verified.

## Run adapted M4

The upstream runner only dispatches `minMax`; M4 SQL and iteration are available through the existing data source. The additional `src/M4Benchmark.java` must be copied from the exact local file used in the recorded run before publishing (see `src/README.md`). From the upstream checkout:

```powershell
Copy-Item ..\ATDM-Project2-MinMaxCache\src\M4Benchmark.java .
javac -cp target/experiments.jar M4Benchmark.java
$workload = '..\ATDM-Project2-MinMaxCache\results\mnf_20m_minmax_results.csv'
java -Xmx4g -cp ".;target/experiments.jar" M4Benchmark $workload '..\mnf_20m_m4_rerun.csv'
```

For a new matched experiment, point M4 at the new full-scale MinMaxCache result CSV instead. Timing boundaries are different as noted above. Do not overwrite original measurements.

## Regenerate plots and statistics

From this repository root:

```powershell
python -m pip install -r requirements.txt
python scripts/analyze_mnf_pilot.py results/mnf_400k_minmax_results.csv --out figures
python scripts/analyze_mnf_20m.py results/mnf_20m_minmax_results.csv --out figures
python scripts/compare_mnf_20m.py
```

The second script also writes a workload CSV into its output directory; the reference workload is already in `results/`. The comparative script checks all 50 IDs and matching timestamps/width, then regenerates the comparison CSV and charts. The repository contains original recorded CSVs and generated figures, not raw database files.

## Reproduction challenges and scope

The reproduction encountered missing PATH entries, an unavailable Maven Winget package, initial PostgreSQL authentication failure, packaging warnings, local database configuration changes, a wide-to-long dataset transformation, and a first-query NullPointerException caused by confusing measurement labels with zero-based indices. The latter was resolved by changing `-measures 2` to `-measures 0`. The README and executable CLI differ; the actual CLI uses `-p` and `-agg`. The adapted runner was required for M4, and RawCache and OM3 remain outside the reproduced scope.

## LLM assistance

ChatGPT was used to plan the reproduction, troubleshoot environment and runtime issues, suggest SQL/PowerShell commands and an adapted Java M4 runner, analyze the recorded CSVs, generate graphs, and organize the report/repository. The experiments were executed on the student's local machine. Review the final report for a detailed, accurate disclosure of the actual assistance and verification performed. No synthetic performance measurements are presented.
