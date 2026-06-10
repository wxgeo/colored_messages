"""
colored_messages
================

A minimal, dependency-free library for printing color-formatted messages
in Linux/macOS terminals using ANSI escape codes.

Typical usage
-------------
The four ``print_*`` helpers cover the most common logging patterns::

    from colored_messages import print_error, print_warning, print_info, print_success

    print_info("Loading configuration…")
    print_success("Server started on port 8080")
    print_warning("Disk usage above 80 %")
    print_error("Connection refused")

Each line renders with a colored, bold tag prefix followed by the message:

    [Info] Loading configuration…
    [OK]   Server started on port 8080
    …

Lower-level helpers
-------------------
When you need finer control you can call :func:`term_color` directly or
use the named color shortcuts (:func:`red`, :func:`green`, :func:`yellow`,
:func:`blue`, :func:`bold`)::

    from colored_messages import term_color, TermColors, bold

    title = bold(term_color("IMPORTANT", TermColors.RED))
    print(f"{title}: please read the release notes before upgrading.")

All formatting is applied with standard ANSI SGR (Select Graphic Rendition)
sequences and requires a terminal that supports them (virtually every
modern Linux/macOS shell does).  No color is added when the string is used
in a non-TTY context; responsibility for TTY detection is left to the caller.

Notes
-----
* The library has **no runtime dependencies** — only the Python standard
  library is required.
* Python 3.10 or later is required (uses ``X | Y`` union syntax in type
  hints).
"""

import sys
from enum import IntEnum
from typing import Any


class TermColors(IntEnum):
    """ANSI color indices for the standard 8-color terminal palette.

    Each member maps to the numerical offset added to the ANSI foreground
    base code (30) or background base code (40).  For example,
    ``TermColors.RED`` equals ``1``, so the ANSI foreground code is
    ``30 + 1 = 31``.

    Members
    -------
    GRAY   : 0
    RED    : 1
    GREEN  : 2
    YELLOW : 3
    BLUE   : 4
    PURPLE : 5
    CYAN   : 6
    WHITE  : 7
    """

    GRAY = 0
    RED = 1
    GREEN = 2
    YELLOW = 3
    BLUE = 4
    PURPLE = 5
    CYAN = 6
    WHITE = 7


def bold(to_print: object) -> str:
    """Wrap *to_print* in ANSI bold codes without affecting the current color.

    The SGR code ``22`` (normal intensity) is used to end bold rather than
    ``0`` (full reset) so that any color applied *around* this call is
    preserved.

    Parameters
    ----------
    to_print:
        Value to format.  Converted to ``str`` via ``f"{to_print}"``.

    Returns
    -------
    str
        The string representation of *to_print* surrounded by ANSI bold
        escape sequences.

    Examples
    --------
    >>> bold("hello")
    '\\x1b[1mhello\\x1b[22m'
    >>> bold(42)
    '\\x1b[1m42\\x1b[22m'
    """
    # Warning: to disable bold, use 22, not 21 (as wrongly documented in many websites...)
    # nor 0 (it would reset color too)
    return f"\033[1m{to_print}\033[22m"


def yellow(to_print: object, bold: bool = False) -> str:
    """Return *to_print* formatted in yellow.

    Parameters
    ----------
    to_print:
        Value to format.  Converted to ``str`` implicitly.
    bold:
        If ``True``, the text is also rendered in bold.

    Returns
    -------
    str
        ANSI-formatted string.

    Examples
    --------
    >>> yellow("warning")
    '\\x1b[33mwarning\\x1b[0m'
    >>> yellow("warning", bold=True)
    '\\x1b[1;33mwarning\\x1b[0m'
    """
    return term_color(to_print, color=TermColors.YELLOW, bold=bold)


def red(to_print: object, bold: bool = False) -> str:
    """Return *to_print* formatted in red.

    Parameters
    ----------
    to_print:
        Value to format.  Converted to ``str`` implicitly.
    bold:
        If ``True``, the text is also rendered in bold.

    Returns
    -------
    str
        ANSI-formatted string.

    Examples
    --------
    >>> red("error")
    '\\x1b[31merror\\x1b[0m'
    >>> red("error", bold=True)
    '\\x1b[1;31merror\\x1b[0m'
    """
    return term_color(to_print, color=TermColors.RED, bold=bold)


def green(to_print: object, bold: bool = False) -> str:
    """Return *to_print* formatted in green.

    Parameters
    ----------
    to_print:
        Value to format.  Converted to ``str`` implicitly.
    bold:
        If ``True``, the text is also rendered in bold.

    Returns
    -------
    str
        ANSI-formatted string.

    Examples
    --------
    >>> green("ok")
    '\\x1b[32mok\\x1b[0m'
    >>> green("ok", bold=True)
    '\\x1b[1;32mok\\x1b[0m'
    """
    return term_color(to_print, color=TermColors.GREEN, bold=bold)


def blue(to_print: object, bold: bool = False) -> str:
    """Return *to_print* formatted in blue.

    Parameters
    ----------
    to_print:
        Value to format.  Converted to ``str`` implicitly.
    bold:
        If ``True``, the text is also rendered in bold.

    Returns
    -------
    str
        ANSI-formatted string.

    Examples
    --------
    >>> blue("info")
    '\\x1b[34minfo\\x1b[0m'
    >>> blue("info", bold=True)
    '\\x1b[1;34minfo\\x1b[0m'
    """
    return term_color(to_print, color=TermColors.BLUE, bold=bold)


def custom_print(msg: str, color: TermColors, title: str, bold: bool = False, **kw: Any) -> None:
    """Print *msg* with a colored ``[title]`` prefix.

    The tag is formatted as ``[title]`` where both brackets and the title
    text share the same *color*.  The message itself is printed in the
    default terminal color immediately after the tag.

    Parameters
    ----------
    msg:
        The message body to print.
    color:
        A :class:`TermColors` member controlling the tag color.
    title:
        Text displayed inside the brackets (e.g. ``"Error"``).
    bold:
        If ``True``, the title text is rendered in bold.
    **kw:
        Additional keyword arguments forwarded verbatim to :func:`print`
        (e.g. ``file=sys.stderr``, ``end=""``, ``flush=True``).
    """
    tag = term_color("[", color) + term_color(title, color, bold=bold) + term_color("]", color)
    print(f"{tag} {msg}", **kw)


def print_error(msg: str) -> None:
    """Print a red ``[Error]`` message to *stderr*.

    Parameters
    ----------
    msg:
        The error message to display.

    Examples
    --------
    >>> import sys
    >>> print_error("file not found")   # prints '[Error] file not found' in red to stderr
    """
    custom_print(msg, TermColors.RED, "Error", bold=True, file=sys.stderr)


def print_warning(msg: str) -> None:
    """Print a yellow ``[Warning]`` message to *stdout*.

    Parameters
    ----------
    msg:
        The warning message to display.

    Examples
    --------
    >>> print_warning("disk usage above 80%")  # prints '[Warning] disk usage above 80%' in yellow
    """
    custom_print(msg, TermColors.YELLOW, "Warning", bold=False)


def print_success(msg: str) -> None:
    """Print a bold green ``[OK]`` message to *stdout*.

    Parameters
    ----------
    msg:
        The success message to display.

    Examples
    --------
    >>> print_success("server started")  # prints '[OK] server started' in bold green
    """
    custom_print(msg, TermColors.GREEN, "OK", bold=True)


def print_info(msg: str) -> None:
    """Print a blue ``[Info]`` message to *stdout*.

    Parameters
    ----------
    msg:
        The informational message to display.

    Examples
    --------
    >>> print_info("loading config")  # prints '[Info] loading config' in blue
    """
    custom_print(msg, TermColors.BLUE, "Info", bold=False)


def term_color(
    string: object,
    color: TermColors | None = None,
    bold: bool = False,
    dim: bool = False,
    italic: bool = False,
    underline: bool = False,
    highlight: bool = False,
    reverse: bool = False,
) -> str:
    """Wrap *string* in ANSI SGR escape sequences for terminal formatting.

    All formatting attributes are combined into a single escape sequence
    for efficiency.  Passing no keyword arguments other than *string* (and
    leaving *color* as ``None``) returns the string unchanged — no codes
    are emitted when there is nothing to format.

    Parameters
    ----------
    string:
        Value to format.  Converted to ``str`` via ``f"{string}"``.
    color:
        Foreground color from :class:`TermColors`, or ``None`` for the
        terminal's default color.
    bold:
        Render text with increased intensity (SGR 1).
    dim:
        Render text with decreased intensity / faint (SGR 2).
    italic:
        Render text in italics (SGR 3).  Not universally supported.
    underline:
        Draw a single underline (SGR 4).
    highlight:
        Apply reverse video / standout mode (SGR 7).  Swaps foreground
        and background colors.
    reverse:
        When combined with *color*, use *color* as the **background**
        color instead of the foreground (adds 10 to the base color code).

    Returns
    -------
    str
        The string representation of *string* wrapped in the requested
        ANSI escape sequences, terminated by ``\\033[0m`` (full reset).
        Returns the plain string (without any codes) when no formatting
        options are active and *color* is ``None``.

    References
    ----------
    ANSI SGR codes: https://misc.flogisoft.com/bash/tip_colors_and_formatting

    Examples
    --------
    >>> term_color('hello world !', TermColors.BLUE, bold=True, underline=True)
    '\\x1b[1;4;34mhello world !\\x1b[0m'
    """
    # doc: https://misc.flogisoft.com/bash/tip_colors_and_formatting
    formatting = [
        (1 if bold else None),
        (2 if dim else None),
        (3 if italic else None),
        (4 if underline else None),
        (7 if highlight else None),
        ((40 if reverse else 30) + color) if color else None,
    ]
    codes = ";".join(str(code) for code in formatting if code is not None)
    return f"\033[{codes}m{string}\033[0m"
