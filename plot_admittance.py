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
import scienceplots  # Enable science plot styles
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


def calculate_fwhm(freq, admittance):
    """
    Calculate FWHM (Full Width at Half Maximum) at 1/sqrt(2) * max level.

    Args:
        freq: Array of frequencies in Hz
        admittance: Array of admittance values in Siemens

    Returns:
        fwhm: FWHM in Hz
        freq_left: Left frequency at threshold
        freq_right: Right frequency at threshold
        threshold: Threshold level (max / sqrt(2))
    """
    max_idx = np.argmax(admittance)
    max_admittance = admittance[max_idx]

    # Calculate threshold at 1/sqrt(2) of maximum
    threshold = max_admittance / np.sqrt(2)

    # Find left crossing (before peak)
    left_idx = None
    for i in range(max_idx, 0, -1):
        if admittance[i] <= threshold:
            # Linear interpolation for more accurate crossing point
            if i < max_idx:
                t = (threshold - admittance[i]) / (admittance[i+1] - admittance[i])
                freq_left = freq[i] + t * (freq[i+1] - freq[i])
            else:
                freq_left = freq[i]
            left_idx = i
            break

    # Find right crossing (after peak)
    right_idx = None
    for i in range(max_idx, len(admittance) - 1):
        if admittance[i] <= threshold:
            # Linear interpolation for more accurate crossing point
            if i > max_idx:
                t = (threshold - admittance[i-1]) / (admittance[i] - admittance[i-1])
                freq_right = freq[i-1] + t * (freq[i] - freq[i-1])
            else:
                freq_right = freq[i]
            right_idx = i
            break

    # If we found both crossings, calculate FWHM
    if left_idx is not None and right_idx is not None:
        fwhm = freq_right - freq_left
        return fwhm, freq_left, freq_right, threshold
    else:
        return None, None, None, threshold


def plot_admittance(freq, admittance, filename):
    """
    Plot admittance vs frequency and mark maximum point, FWHM, and Q-factor.

    Args:
        freq: Array of frequencies in Hz
        admittance: Array of admittance values in Siemens
        filename: Original filename for plot title
    """
    # Apply IEEE style from scienceplots
    plt.style.use(['science', 'ieee'])

    # Find maximum admittance
    max_idx = np.argmax(admittance)
    max_freq = freq[max_idx]
    max_admittance = admittance[max_idx]

    # Calculate FWHM and Q-factor
    fwhm, freq_left, freq_right, threshold = calculate_fwhm(freq, admittance)

    # Create plot (use IEEE style default figsize)
    fig, ax = plt.subplots()

    # Plot admittance
    ax.plot(freq / 1e6, admittance * 1e3, 'b-', linewidth=1.5, label='Admittance')

    # Mark maximum point
    ax.plot(max_freq / 1e6, max_admittance * 1e3, 'ro', markersize=10,
            label=f'Peak: {max_admittance*1e3:.3f} mS @ {max_freq/1e6:.4f} MHz')

    # Plot FWHM if calculated successfully
    if fwhm is not None:
        # Horizontal line at threshold level
        ax.axhline(y=threshold * 1e3, color='g', linestyle='--', linewidth=1.5, alpha=0.7,
                   label=r'Threshold ($1/\sqrt{2} \times$ max)')

        # Vertical lines at FWHM boundaries
        ax.axvline(x=freq_left / 1e6, color='g', linestyle=':', linewidth=1.5, alpha=0.5)
        ax.axvline(x=freq_right / 1e6, color='g', linestyle=':', linewidth=1.5, alpha=0.5)

        # Mark FWHM points
        ax.plot([freq_left / 1e6, freq_right / 1e6], [threshold * 1e3, threshold * 1e3],
                'go', markersize=8)

        # Calculate Q-factor
        q_factor = max_freq / fwhm

        # Add text box with metrics in upper right corner (to avoid title overlap)
        annotation_text = (
            f'Peak: {max_admittance*1e3:.3f} mS\n'
            f'$f_0$: {max_freq/1e6:.4f} MHz\n'
            f'FWHM: {fwhm/1e3:.2f} kHz\n'
            f'$Q$: {q_factor:.1f}'
        )
        # Use axes coordinates to place box in upper right, avoiding title
        ax.text(0.98, 0.65, annotation_text,
                transform=ax.transAxes,
                fontsize=9,
                verticalalignment='top',
                horizontalalignment='right',
                bbox=dict(boxstyle='round,pad=0.5', facecolor='wheat', alpha=0.8))

        # Keep the arrow pointing to peak
        ax.annotate('', xy=(max_freq / 1e6, max_admittance * 1e3),
                    xytext=(0.98, 0.65), textcoords='axes fraction',
                    arrowprops=dict(arrowstyle='->', color='red', lw=1.5))

        # Add FWHM annotation
        fwhm_mid = (freq_left + freq_right) / 2e6
        ax.annotate(f'FWHM = {fwhm/1e3:.2f} kHz',
                    xy=(fwhm_mid, threshold * 1e3),
                    xytext=(0, -25), textcoords='offset points',
                    fontsize=9, color='green',
                    bbox=dict(boxstyle='round,pad=0.3', fc='lightgreen', alpha=0.7),
                    ha='center')
    else:
        # If FWHM calculation failed, show basic annotation
        annotation_text = (
            f'Peak: {max_admittance*1e3:.3f} mS\n'
            f'$f_0$: {max_freq/1e6:.4f} MHz'
        )
        ax.text(0.98, 0.65, annotation_text,
                transform=ax.transAxes,
                fontsize=9,
                verticalalignment='top',
                horizontalalignment='right',
                bbox=dict(boxstyle='round,pad=0.5', facecolor='wheat', alpha=0.8))
        ax.annotate('', xy=(max_freq / 1e6, max_admittance * 1e3),
                    xytext=(0.98, 0.65), textcoords='axes fraction',
                    arrowprops=dict(arrowstyle='->', color='red', lw=1.5))

    # Labels and formatting (IEEE style handles font sizes)
    ax.set_xlabel('Frequency (MHz)')
    ax.set_ylabel('Admittance (mS)')
    ax.set_title(f'Admittance Spectrum: {os.path.basename(filename)}')
    ax.legend(loc='upper left')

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
