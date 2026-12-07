"""Tests for the ``@@``/``@@@`` mention completer popup."""

from __future__ import annotations

from qtpy.QtWidgets import QListView

from ayon_ui_qt.components.comment_completion import (
    MentionCompleterModel,
    UserCompleterDelegate,
    preselect_completer_row,
)
from ayon_ui_qt.data_models import MentionEntity


def _task(label: str, shot: str, current: bool = False) -> MentionEntity:
    return MentionEntity(
        id=f"{shot}-{label}",
        label=label,
        type="task",
        detail=f"/shots/{shot}",
        current=current,
    )


def _popup(qtbot, entities: list[MentionEntity]) -> QListView:
    popup = QListView()
    qtbot.addWidget(popup)
    popup.setModel(MentionCompleterModel(entities, popup))
    popup.setItemDelegate(UserCompleterDelegate(popup))
    return popup


def test_mention_entity_is_not_current_by_default():
    assert MentionEntity(id="1", label="comp", type="task").current is False


def test_first_row_is_preselected_when_it_is_current(qtbot):
    popup = _popup(
        qtbot,
        [_task("comp", "sh010", current=True), _task("comp", "sh020")],
    )
    assert preselect_completer_row(popup) is True
    assert popup.currentIndex().row() == 0


def test_nothing_is_preselected_without_a_current_row(qtbot):
    popup = _popup(qtbot, [_task("comp", "sh010"), _task("comp", "sh020")])
    assert preselect_completer_row(popup) is False
    assert not popup.currentIndex().isValid()


def test_a_single_row_is_preselected(qtbot):
    popup = _popup(qtbot, [_task("comp", "sh010")])
    assert preselect_completer_row(popup) is True
    assert popup.currentIndex().row() == 0


def test_empty_popup_selects_nothing(qtbot):
    assert preselect_completer_row(_popup(qtbot, [])) is False


def test_current_rows_paint_differently(qtbot):
    """A current row is marked: its pixels differ from a plain row's."""
    popup = _popup(
        qtbot, [_task("comp", "sh010", current=True), _task("comp", "sh010")]
    )
    popup.resize(320, 80)
    popup.show()
    qtbot.waitExposed(popup)
    image = popup.grab().toImage()
    row_height = popup.sizeHintForRow(0)
    current_row = image.copy(0, 0, image.width(), row_height)
    plain_row = image.copy(0, row_height, image.width(), row_height)
    assert current_row != plain_row
    # the accent bar sits on the left edge of the current row only
    middle = row_height // 2
    assert current_row.pixelColor(1, middle) != plain_row.pixelColor(1, middle)
