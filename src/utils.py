"""
Utility functions for CronPilot CLI output formatting.
Provides colorful terminal output, table rendering, and banner display.
"""

import os
import sys
import time


class Colors:
    """ANSI color codes for terminal output."""
    RESET = "\033[0m"
    BOLD = "\033[1m"
    DIM = "\033[2m"
    RED = "\033[91m"
    GREEN = "\033[92m"
    YELLOW = "\033[93m"
    BLUE = "\033[94m"
    MAGENTA = "\033[95m"
    CYAN = "\033[96m"
    WHITE = "\033[97m"


def _supports_color():
    """Check if the terminal supports color output."""
    if os.environ.get("NO_COLOR"):
        return False
    if os.name == "nt":
        return bool(os.environ.get("ANSICON") or os.environ.get("WT_SESSION"))
    return hasattr(sys.stdout, "isatty") and sys.stdout.isatty()


# Enable/disable colors based on terminal support
USE_COLOR = _supports_color()


def _c(code, text):
    """Apply color code to text if colors are supported."""
    if USE_COLOR:
        return f"{code}{text}{Colors.RESET}"
    return text


def print_success(msg):
    """Print a success message in green."""
    print(_c(Colors.GREEN, msg))


def print_error(msg):
    """Print an error message in red."""
    print(_c(Colors.RED, msg), file=sys.stderr)


def print_warning(msg):
    """Print a warning message in yellow."""
    print(_c(Colors.YELLOW, msg))


def print_info(msg):
    """Print an informational message in cyan."""
    print(_c(Colors.CYAN, msg))


def print_bold(msg):
    """Print a bold message."""
    print(_c(Colors.BOLD, msg))


def print_dim(msg):
    """Print a dimmed message."""
    print(_c(Colors.DIM, msg))


def print_banner(title):
    """Print a section banner."""
    width = 56
    padding = width - len(title) - 4
    left_pad = padding // 2
    right_pad = padding - left_pad
    line = f"{'═' * 3} {title} {'═' * right_pad}"
    print(_c(Colors.BOLD + Colors.CYAN, line))


def print_table(headers, rows, max_col_width=30):
    """
    Print a formatted table.

    Args:
        headers: List of column header strings
        rows: List of row lists
        max_col_width: Maximum width for each column
    """
    if not rows:
        print_warning("No data to display.")
        return

    # Calculate column widths
    col_widths = []
    for i, header in enumerate(headers):
        max_width = len(header)
        for row in rows:
            if i < len(row):
                cell = str(row[i])
                # Strip ANSI codes for width calculation
                import re
                clean = re.sub(r'\033\[[0-9;]*m', '', cell)
                max_width = max(max_width, len(clean))
        col_widths.append(min(max_width, max_col_width))

    # Print header
    header_line = "  "
    for i, header in enumerate(headers):
        cell = header.ljust(col_widths[i])
        header_line += _c(Colors.BOLD, cell) + "  "
    print(header_line)

    # Print separator
    sep = "  "
    for w in col_widths:
        sep += "─" * w + "  "
    print(_c(Colors.DIM, sep))

    # Print rows
    for row in rows:
        line = "  "
        for i, cell in enumerate(row):
            cell_str = str(cell)
            # Truncate if needed
            import re
            clean = re.sub(r'\033\[[0-9;]*m', '', cell_str)
            if len(clean) > col_widths[i]:
                # Truncate but preserve ANSI codes
                cell_str = cell_str[:col_widths[i] + 20]  # Extra for ANSI codes
            line += cell_str.ljust(col_widths[i] + 20) + "  "
        print(line)


def print_progress(current, total, prefix="", width=30):
    """
    Print a progress bar.

    Args:
        current: Current progress value
        total: Total value
        prefix: Text prefix
        width: Progress bar width in characters
    """
    if total == 0:
        percent = 100
    else:
        percent = int(current / total * 100)
    filled = int(width * percent / 100)
    bar = "█" * filled + "░" * (width - filled)
    sys.stdout.write(f"\r  {prefix} [{bar}] {percent}%")
    sys.stdout.flush()
    if percent >= 100:
        print()


def print_spinner(text, duration=2):
    """
    Print a spinning animation.

    Args:
        text: Text to display
        duration: Duration in seconds
    """
    frames = ["⠋", "⠙", "⠹", "⠸", "⠼", "⠴", "⠦", "⠧", "⠇", "⠏"]
    end_time = time.time() + duration
    i = 0
    while time.time() < end_time:
        frame = frames[i % len(frames)]
        sys.stdout.write(f"\r  {frame} {text}")
        sys.stdout.flush()
        time.sleep(0.1)
        i += 1
    sys.stdout.write(f"\r  ✅ {text}\n")
    sys.stdout.flush()
