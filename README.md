# Do Social Media Boycotts Move Stock Prices?

**Research Question:** Do consumer boycotts organized on social media affect stock returns, despite receiving no coverage in professional financial news?

## Key Finding

**Null Result:** Social media boycotts do not move stock prices. Of 850 brand-days with measurable boycott activity on social media, we find no significant effect on abnormal returns (CAR ≈ 0).

**Information Asymmetry:** Professional financial news almost completely ignores consumer boycotts:
- **Social media:** 850 boycott-days detected
- **Financial news (RavenPack):** 2 incidental mentions
- **Ratio:** 425:1

**Contrast with Labor Events:** Same-firm comparison shows labor strikes (with news coverage) generate -2% CAR, while boycotts (without coverage) generate 0% CAR.

## Data Sources

| Source | Description | Coverage |
|--------|-------------|----------|
| **Brandwatch** | Social media posts (Twitter, Reddit, Tumblr, Facebook) | 2019-2024 |
| **RavenPack** | Professional financial news events | 2019-2024 |
| **Refinitiv/Eikon** | Stock prices and market returns | 2019-2024 |
| **Yahoo Finance** | S&P 500 index (backup) | 2019-2024 |

## Sample

| Brand | Ticker | Boycott Events | Primary Boycott Theme |
|-------|--------|----------------|----------------------|
| Starbucks | SBUX.OQ | 13 | Gaza/Palestine, BLM, Unions |
| Wendy's | WEN.OQ | 37 | Farmworker rights (CIW) |
| Chipotle | CMG.N | 10 | Price increases |
| Krispy Kreme | DNUT.OQ | 0 | (minimal activity) |

## Repository Structure

```
boycott-risk-attention/
├── src/                          # Core modules
│   ├── etl/                      # Data processing pipelines
│   │   ├── build_event_study.py  # Main event study pipeline
│   │   └── ...
│   └── boycott_risk/             # Package modules
│       ├── ravenpack/            # RavenPack API utilities
│       └── refinitiv/            # Refinitiv/Eikon utilities
├── scripts/                      # Analysis scripts
│   ├── robustness_analysis.py    # Robustness checks
│   ├── extended_analysis.py      # Additional analyses
│   └── final_cleanup.py          # Summary statistics
├── data/
│   ├── raw/                      # Raw data (not in repo)
│   └── processed/                # Processed data + documentation
│       ├── layer1_clean_posts.parquet
│       ├── layer2_brand_day_panel.parquet
│       ├── event_study_cars.parquet
│       └── *.md                  # Documentation files
└── notebooks/                    # Exploratory notebooks
```

## Reproduction

### Prerequisites

```bash
# Clone the repository
git clone https://github.com/YOUR_USERNAME/boycott-risk-attention.git
cd boycott-risk-attention

# Create virtual environment
python3 -m venv .venv
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### API Keys Required

Create a `.env` file with your API credentials:

```bash
# .env
EIKON_APP_KEY=your_refinitiv_key_here
RP_API_KEY=your_ravenpack_key_here
```

### Data Access

**Included in repo:**
- Processed data files (parquet, CSV)
- Event study results
- Documentation

**Not included (requires licenses):**
- Raw Brandwatch exports (~425MB)
- Raw RavenPack news data
- Refinitiv/Eikon requires desktop app running

### Running the Analysis

```bash
# Build event study from processed data
python src/etl/build_event_study.py

# Run robustness checks
python scripts/robustness_analysis.py

# Run extended analysis
python scripts/extended_analysis.py
```

## Key Results

### Main Event Study

| Window | Mean CAR | t-stat | p-value | N |
|--------|----------|--------|---------|---|
| [-1, +1] | +0.05% | 0.24 | 0.81 | 60 |
| [-1, +5] | -0.37% | -1.77 | 0.08 | 60 |
| [-5, +5] | -0.22% | -0.62 | 0.54 | 60 |

### Starbucks Labor vs Boycott (Same-Firm Comparison)

| Event Type | Mean CAR | N | News Coverage |
|------------|----------|---|---------------|
| Labor (strikes, wages) | **-2.01%*** | 4 | 100% |
| Boycott (social media) | -0.01% | 59 | 0% |

*Difference: t = -7.84, p < 0.001*

## Citation

```bibtex
@unpublished{boycott2024,
  title={Do Social Media Boycotts Move Stock Prices? Evidence from Consumer Activism},
  author={[Author]},
  year={2024},
  note={Working Paper}
}
```

## License

[Add appropriate license]
