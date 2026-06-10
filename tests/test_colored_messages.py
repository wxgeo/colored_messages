"""Tests for the colored_messages library."""

import sys
from io import StringIO

import pytest

from colored_messages import (
    TermColors,
    blue,
    bold,
    custom_print,
    green,
    print_error,
    print_info,
    print_success,
    print_warning,
    red,
    term_color,
    yellow,
)

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

ESC = "\033["
RESET = "\033[0m"


def ansi(codes: str, text: str) -> str:
    """Build an expected ANSI escape string."""
    return f"{ESC}{codes}m{text}{RESET}"


# ---------------------------------------------------------------------------
# TermColors
# ---------------------------------------------------------------------------


class TestTermColors:
    def test_values(self):
        assert TermColors.GRAY == 0
        assert TermColors.RED == 1
        assert TermColors.GREEN == 2
        assert TermColors.YELLOW == 3
        assert TermColors.BLUE == 4
        assert TermColors.PURPLE == 5
        assert TermColors.CYAN == 6
        assert TermColors.WHITE == 7

    def test_is_int_enum(self):
        assert isinstance(TermColors.RED, int)


# ---------------------------------------------------------------------------
# term_color
# ---------------------------------------------------------------------------


class TestTermColor:
    def test_color_only(self):
        assert term_color("hi", TermColors.RED) == ansi("31", "hi")

    def test_bold_and_color(self):
        assert term_color("hi", TermColors.GREEN, bold=True) == ansi("1;32", "hi")

    def test_underline_bold_color(self):
        # Codes are emitted in declaration order: bold(1), underline(4), color(34)
        result = term_color("hello world !", TermColors.BLUE, bold=True, underline=True)
        assert result == ansi("1;4;34", "hello world !")

    def test_dim(self):
        assert term_color("x", TermColors.WHITE, dim=True) == ansi("2;37", "x")

    def test_italic(self):
        assert term_color("x", TermColors.CYAN, italic=True) == ansi("3;36", "x")

    def test_highlight(self):
        assert term_color("x", TermColors.PURPLE, highlight=True) == ansi("7;35", "x")

    def test_reverse_uses_background_code(self):
        # reverse=True → base 40 instead of 30
        result = term_color("x", TermColors.RED, reverse=True)
        assert result == ansi("41", "x")

    def test_no_color_no_formatting(self):
        # With no options and no color only the empty-codes escape is emitted.
        result = term_color("plain")
        assert result.startswith(ESC)
        assert "plain" in result
        assert result.endswith(RESET)

    def test_non_string_input_is_coerced(self):
        result = term_color(42, TermColors.BLUE)
        assert "42" in result

    def test_all_formatting_flags(self):
        result = term_color(
            "x",
            TermColors.RED,
            bold=True,
            dim=True,
            italic=True,
            underline=True,
            highlight=True,
        )
        # Codes appear in declaration order: 1, 2, 3, 4, 7, 31
        assert result == ansi("1;2;3;4;7;31", "x")

    def test_reset_at_end(self):
        assert term_color("x", TermColors.RED).endswith(RESET)


# ---------------------------------------------------------------------------
# bold
# ---------------------------------------------------------------------------


class TestBold:
    def test_basic(self):
        assert bold("hello") == "\033[1mhello\033[22m"

    def test_non_string(self):
        assert bold(99) == "\033[1m99\033[22m"

    def test_does_not_use_full_reset(self):
        # Must use 22 (normal intensity), not 0 (which resets color too)
        result = bold("x")
        assert "\033[22m" in result
        assert "\033[0m" not in result


# ---------------------------------------------------------------------------
# Named color shortcuts
# ---------------------------------------------------------------------------


class TestColorShortcuts:
    @pytest.mark.parametrize(
        "fn, color_code",
        [
            (red, 31),
            (green, 32),
            (yellow, 33),
            (blue, 34),
        ],
    )
    def test_plain(self, fn, color_code):
        result = fn("text")
        assert result == ansi(str(color_code), "text")

    @pytest.mark.parametrize(
        "fn, color_code",
        [
            (red, 31),
            (green, 32),
            (yellow, 33),
            (blue, 34),
        ],
    )
    def test_bold(self, fn, color_code):
        result = fn("text", bold=True)
        assert result == ansi(f"1;{color_code}", "text")

    def test_non_string_input(self):
        assert "3.14" in red(3.14)


# ---------------------------------------------------------------------------
# custom_print
# ---------------------------------------------------------------------------


class TestCustomPrint:
    def _capture(self, fn, *args, **kwargs):
        buf = StringIO()
        fn(*args, **kwargs, file=buf)
        return buf.getvalue()

    def test_tag_structure(self):
        output = self._capture(custom_print, "hello", TermColors.RED, "MyTag")
        # The output must contain the tag text and the message
        assert "MyTag" in output
        assert "hello" in output

    def test_tag_uses_color(self):
        output = self._capture(custom_print, "msg", TermColors.GREEN, "T")
        # Green foreground code (32) must appear somewhere in the tag
        assert "32" in output

    def test_bold_title(self):
        output = self._capture(custom_print, "msg", TermColors.BLUE, "T", bold=True)
        # Bold code (1) must appear
        assert "1" in output

    def test_extra_kwargs_forwarded(self):
        buf = StringIO()
        custom_print("msg", TermColors.RED, "T", file=buf, end="|")
        assert buf.getvalue().endswith("|")


# ---------------------------------------------------------------------------
# print_* convenience functions
# ---------------------------------------------------------------------------


class TestPrintFunctions:
    def _capture_stdout(self, fn, msg):
        buf = StringIO()
        fn.__wrapped__(msg) if hasattr(fn, "__wrapped__") else None
        old = sys.stdout
        sys.stdout = buf
        try:
            fn(msg)
        finally:
            sys.stdout = old
        return buf.getvalue()

    def _capture_stderr(self, fn, msg):
        buf = StringIO()
        old = sys.stderr
        sys.stderr = buf
        try:
            fn(msg)
        finally:
            sys.stderr = old
        return buf.getvalue()

    def test_print_error_goes_to_stderr(self):
        out = self._capture_stderr(print_error, "boom")
        assert "Error" in out
        assert "boom" in out

    def test_print_error_not_on_stdout(self):
        out = self._capture_stdout(print_error, "boom")
        assert out == ""

    def test_print_warning_contains_tag(self):
        out = self._capture_stdout(print_warning, "careful")
        assert "Warning" in out
        assert "careful" in out

    def test_print_success_contains_tag(self):
        out = self._capture_stdout(print_success, "done")
        assert "OK" in out
        assert "done" in out

    def test_print_info_contains_tag(self):
        out = self._capture_stdout(print_info, "fyi")
        assert "Info" in out
        assert "fyi" in out

    def test_print_error_uses_red(self):
        out = self._capture_stderr(print_error, "x")
        assert "31" in out  # red foreground code

    def test_print_warning_uses_yellow(self):
        out = self._capture_stdout(print_warning, "x")
        assert "33" in out  # yellow foreground code

    def test_print_success_uses_green(self):
        out = self._capture_stdout(print_success, "x")
        assert "32" in out  # green foreground code

    def test_print_info_uses_blue(self):
        out = self._capture_stdout(print_info, "x")
        assert "34" in out  # blue foreground code
