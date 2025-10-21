# Piezo Impedance Analysis

Analysis and visualization tools for piezoelectric impedance measurements from HIOKI IM7581 impedance analyzer.

## Features

- Read and parse HIOKI IM7581 CSV data files
- Plot admittance spectra with automatic peak detection
- Annotate resonance frequencies and maximum admittance values

## Installation

1. Create and activate virtual environment:
```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

For development dependencies:
```bash
pip install -r requirements-dev.txt
```

## Usage

### Plot Admittance Spectrum

```bash
python plot_admittance.py data/Reference_Broad_1-3MHz_175711.CSV
```

This will display an interactive plot showing:
- Admittance vs. frequency
- Peak admittance marked with value and frequency
- Annotated resonance point

## Project Structure

```
.
├── plot_admittance.py      # Main plotting script
├── data/                   # Measurement data (CSV + BMP files)
├── venv/                   # Python virtual environment
├── requirements.txt        # Core dependencies
├── requirements-dev.txt    # Development dependencies
└── pyproject.toml         # Project configuration
```

## Data Format

The HIOKI IM7581 CSV files contain:
- 21-line header with instrument settings
- Data columns: No., FREQ[Hz], LEVEL, SPEED, AVG, DELAY[s], Y[S], PHASE[deg], G[S], B[S]

## Development

### VSCode Setup

The project includes VSCode configuration for:
- Python formatting (Black, autopep8)
- Linting (flake8, pylint)
- Testing (pytest)
- Jupyter notebook support

### Running Tests

```bash
pytest -q
```

### Code Formatting

```bash
black .
isort .
```

### Linting

```bash
flake8 .
pylint *.py
```

## License

Proprietary - Internal Use Only

## Author

Tatsuki Sasamura (tatsuki.sasamura@ieee.org)
