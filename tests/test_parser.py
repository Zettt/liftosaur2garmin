"""Tests for the Liftosaur history record parser."""

from __future__ import annotations

from liftosaur2garmin.parser import _parse_header, parse_history_record


HEADER_SUFFIX = " / exercises: {"


class TestParseHeader:
    def test_basic_header(self):
        header = '2024-01-15T10:30:00.000Z / program: "My Program" / dayName: "Push Day" / week: 3 / day: 1 / dayInWeek: 2 / duration: 3600s' + HEADER_SUFFIX
        result = _parse_header(header)
        assert result["date"] == "2024-01-15T10:30:00.000Z"
        assert result["program"] == "My Program"
        assert result["dayName"] == "Push Day"
        assert result["week"] == 3
        assert result["day"] == 1
        assert result["dayInWeek"] == 2
        assert result["duration_seconds"] == 3600

    def test_undefined_week_values(self):
        header = "2024-01-15T10:30:00.000Z / week: undefined / day: undefined / dayInWeek: undefined / duration: 1800s" + HEADER_SUFFIX
        result = _parse_header(header)
        assert "week" not in result
        assert "day" not in result
        assert "dayInWeek" not in result
        assert result["duration_seconds"] == 1800

    def test_mixed_undefined_and_valid(self):
        header = '2024-01-15T10:30:00.000Z / program: "Test" / week: undefined / day: 5 / duration: 900s' + HEADER_SUFFIX
        result = _parse_header(header)
        assert result["program"] == "Test"
        assert "week" not in result
        assert result["day"] == 5
        assert result["duration_seconds"] == 900


class TestParseHistoryRecord:
    NEXTSET_TEXT = (
        "// NextSet session session-15\n"
        '2026-10-18 07:38:54 +00:00 / program: "Machine Full Body AB" / dayName: "Full Body A" / week: 1 / dayInWeek: 1 / duration: 2s / exercises: {\n'
        "  Seated Row, Leverage Machine / 3x8 55kg / warmup: 1x10 35kg / target: 3x8 55kg 120s\n"
        "  Dead Bug / 1x1 0kg 60s, 1x1 0kg 36s / target: 2x1 0kg 35s+|60s\n"
        "}"
    )

    def test_leading_comment_line_is_skipped(self):
        result = parse_history_record({"id": 1, "text": self.NEXTSET_TEXT})
        assert result["title"] == "Machine Full Body AB: Full Body A"
        assert result["start_time"] == "2026-10-18T07:38:54Z"
        assert [exercise["title"] for exercise in result["exercises"]] == ["Seated Row, Leverage Machine", "Dead Bug"]

    def test_implausibly_short_duration_is_estimated(self):
        result = parse_history_record({"id": 1, "text": self.NEXTSET_TEXT})
        assert result["duration_seconds"] >= 10 * 60

    def test_real_duration_is_kept(self):
        text = self.NEXTSET_TEXT.replace("duration: 2s", "duration: 2512s")
        result = parse_history_record({"id": 1, "text": text})
        assert result["duration_seconds"] == 2512
