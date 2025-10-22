# Piezo Impedance Analysis

Analysis and visualization tools for piezoelectric impedance measurements from HIOKI IM7581 impedance analyzer.

## Features

- Read and parse HIOKI IM7581 CSV data files
- Plot admittance spectra with automatic peak detection
- Calculate FWHM and Quality factor for resonator characterization
- IEEE-style publication-ready plots using scienceplots
- Annotate resonance frequencies and maximum admittance values

## Installation

### Option 1: Manual Setup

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

### Option 2: Using direnv (Recommended)

This project uses [direnv](https://direnv.net/) for automatic environment management.

1. Install direnv (if not already installed):
```bash
# Ubuntu/Debian
sudo apt install direnv

# macOS
brew install direnv
```

2. Add direnv hook to your shell (add to ~/.bashrc or ~/.zshrc):
```bash
eval "$(direnv hook bash)"  # for bash
# or
eval "$(direnv hook zsh)"   # for zsh
```

3. Allow direnv for this project:
```bash
cd /path/to/Piezo_Impedance_Analysis_2025-10-21
direnv allow
```

The virtual environment will activate automatically when you enter the directory!

## Usage

### Quick Commands (with direnv)

When using direnv, you have access to convenient shortcut commands:

```bash
# Plot a specific data file
plot data/Reference_Broad_1-3MHz_175711.CSV

# Plot all data files
plot-all

# Run tests
test

# Run tests with coverage
test-cov

# Lint code
lint

# Format code (black + isort)
format

# Run all checks (format + lint + test)
check

# Clean up generated files
clean
```

### Plot Admittance Spectrum (Manual)

```bash
# Basic usage - saves plot to output/ directory
python plot_admittance.py data/Reference_Broad_1-3MHz_175711.CSV

# Save as PDF
python plot_admittance.py data/Reference_Broad_1-3MHz_175711.CSV -f pdf

# Custom output directory
python plot_admittance.py data/Reference_Broad_1-3MHz_175711.CSV -o plots

# Show interactively (requires X11/display server)
python plot_admittance.py data/Reference_Broad_1-3MHz_175711.CSV --show
```

**Output**: Plots are automatically saved to the `output/` directory (or custom directory with `-o`).

**Plot features**:
- Admittance vs. frequency spectrum
- Peak admittance marked with value and frequency
- FWHM (Full Width at Half Maximum) at 1/√2 × max level
- Quality factor Q = f₀ / FWHM (measure of resonator sharpness)
- Visual indicators for FWHM boundaries (green dashed/dotted lines)
- IEEE publication style with LaTeX rendering
- High resolution (300 DPI) for journal publications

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
