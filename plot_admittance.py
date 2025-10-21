#!/usr/bin/env python3
"""
Plot admittance spectrum from HIOKI impedance analyzer CSV data.
Marks the maximum admittance point with its value.

Usage:
    python plot_admittance.py <csv_file> [options]

Options:
    --save, -s          Save plot to file (default: True)
    --show              Show plot interactively (requires display)
    --output DIR, -o    Output directory (default: output/)
    --format FMT, -f    Output format: png, pdf, svg (default: png)

Example:
    python plot_admittance.py data/Reference_Broad_1-3MHz_175711.CSV
    python plot_admittance.py data/Plate1_Medium_1.8-2.2MHz_180449.CSV --show
    python plot_admittance.py data/Plate1_Medium_1.8-2.2MHz_180449.CSV -o plots -f pdf
"""

import sys
import os
import argparse
import numpy as np
import matplotlib
matplotlib.use('Agg')  # Use non-interactive backend by default
import matplotlib.pyplot as plt
import csv


def read_hioki_csv(filename):
    """
    Read HIOKI IM7581 CSV file and extract frequency and admittance data.

    Args:
        filename: Path to CSV file

    Returns:
        freq: Array of frequencies in Hz
        admittance: Array of admittance values in Siemens
    """
    freq = []
    admittance = []

    with open(filename, 'r') as f:
        reader = csv.reader(f)

        # Skip header lines (first 21 lines)
        for _ in range(21):
            next(reader)

        # Read data
        for row in reader:
            try:
                # Column 1: FREQ[Hz], Column 7: Y[S]
                freq.append(float(row[1]))
                admittance.append(float(row[7]))
            except (ValueError, IndexError):
                continue

    return np.array(freq), np.array(admittance)


def plot_admittance(freq, admittance, filename):
    """
    Plot admittance vs frequency and mark maximum point.

    Args:
        freq: Array of frequencies in Hz
        admittance: Array of admittance values in Siemens
        filename: Original filename for plot title
    """
    # Find maximum admittance
    max_idx = np.argmax(admittance)
    max_freq = freq[max_idx]
    max_admittance = admittance[max_idx]

    # Create plot
    fig, ax = plt.subplots(figsize=(10, 6))

    # Plot admittance
    ax.plot(freq / 1e6, admittance * 1e3, 'b-', linewidth=1.5, label='Admittance')

    # Mark maximum point
    ax.plot(max_freq / 1e6, max_admittance * 1e3, 'ro', markersize=10,
            label=f'Max: {max_admittance*1e3:.3f} mS @ {max_freq/1e6:.4f} MHz')

    # Add annotation for maximum point
    ax.annotate(f'{max_admittance*1e3:.3f} mS\n{max_freq/1e6:.4f} MHz',
                xy=(max_freq / 1e6, max_admittance * 1e3),
                xytext=(10, 10), textcoords='offset points',
                fontsize=10, color='red',
                bbox=dict(boxstyle='round,pad=0.5', fc='yellow', alpha=0.7),
                arrowprops=dict(arrowstyle='->', connectionstyle='arc3,rad=0', color='red'))

    # Labels and formatting
    ax.set_xlabel('Frequency (MHz)', fontsize=12)
    ax.set_ylabel('Admittance (mS)', fontsize=12)
    ax.set_title(f'Admittance Spectrum: {os.path.basename(filename)}', fontsize=14, fontweight='bold')
    ax.grid(True, alpha=0.3)
    ax.legend(loc='best', fontsize=10)

    plt.tight_layout()
    return fig


def main():
    """Main function to handle command line arguments and plotting."""
    parser = argparse.ArgumentParser(
        description='Plot admittance spectrum from HIOKI impedance analyzer CSV data.'
    )
    parser.add_argument('csv_file', help='Path to CSV file')
    parser.add_argument('--save', '-s', action='store_true', default=True,
                        help='Save plot to file (default: True)')
    parser.add_argument('--show', action='store_true', default=False,
                        help='Show plot interactively (requires display)')
    parser.add_argument('--output', '-o', default='output',
                        help='Output directory (default: output/)')
    parser.add_argument('--format', '-f', default='png',
                        choices=['png', 'pdf', 'svg'],
                        help='Output format (default: png)')

    args = parser.parse_args()

    try:
        # Read data
        print(f"Reading data from: {args.csv_file}")
        freq, admittance = read_hioki_csv(args.csv_file)
        print(f"Loaded {len(freq)} data points")

        # Plot
        fig = plot_admittance(freq, admittance, args.csv_file)

        # Save plot
        if args.save:
            # Create output directory if it doesn't exist
            os.makedirs(args.output, exist_ok=True)

            # Generate output filename
            base_name = os.path.splitext(os.path.basename(args.csv_file))[0]
            output_file = os.path.join(args.output, f"{base_name}.{args.format}")

            # Save figure
            fig.savefig(output_file, dpi=300, bbox_inches='tight')
            print(f"✓ Plot saved to: {output_file}")

        # Display (if requested and display available)
        if args.show:
            try:
                plt.show()
            except Exception as e:
                print(f"Warning: Cannot display plot (no display available): {e}")

    except FileNotFoundError:
        print(f"Error: File '{args.csv_file}' not found")
        sys.exit(1)
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
