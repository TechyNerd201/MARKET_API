# IFinance

Market-data connectors and instrument-master ingestion for Indian equities.

## Project layout

```text
configs/                         YAML configuration
connectors/market_data/          Common market-data interface and Yahoo adapter
connectors/instrument_master/    NSE/BSE instrument-master parsers
data/raw/instrument_master/      Original exchange files, dated by download
data/processed/instrument_master/Normalized local outputs (temporary)
ingestion/                       Reusable ingestion workflows
scripts/                         Manually invoked entry points
examples/                        Small runnable demonstrations
utils/                           Shared helpers, including YAML loading
orchestration/                   Dagster definitions (add when Dagster is introduced)
```

## Instrument master workflow

For the current manual workflow, place the unchanged NSE and BSE source files in:

```text
data/raw/instrument_master/nse/
data/raw/instrument_master/bse/
```

Use dated filenames so each source snapshot is preserved. The parsers belong in
`connectors/instrument_master/`; shared normalization and loading belong in
`ingestion/`. A manual command belongs in `scripts/`. Later, Dagster should call
the same download, parse, and load functions rather than duplicating their logic.

## Configuration

Keep YAML configuration files in `configs/`.

## Current follow-up

- Add NSE and BSE instrument-master parsers for the manually downloaded files.
- Add Dagster orchestration after the manual ingestion flow is working.
