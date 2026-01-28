from PyQt5.QtWidgets import QWidget, QHBoxLayout, QVBoxLayout, QFrame, QSizePolicy


class ResponsiveLayoutManager:
    def __init__(self, breakpoint, on_desktop, on_mobile):
        self.breakpoint = breakpoint
        self.on_desktop = on_desktop
        self.on_mobile = on_mobile
        self._is_desktop = None

    def update(self, width):
        is_desktop = width >= self.breakpoint
        if self._is_desktop == is_desktop:
            return
        self._is_desktop = is_desktop
        if is_desktop:
            self.on_desktop()
        else:
            self.on_mobile()


def build_centered_container(max_width=1100, padding=18, use_card=True):
    outer = QWidget()
    row = QHBoxLayout(outer)
    row.setContentsMargins(18, 18, 18, 18)
    row.setSpacing(0)
    row.addStretch(1)

    if use_card:
        container = QFrame()
        container.setObjectName("card")
    else:
        container = QWidget()
    container.setMaximumWidth(max_width)
    container.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Maximum)

    inner = QVBoxLayout(container)
    inner.setContentsMargins(padding, padding, padding, padding)
    inner.setSpacing(12)

    row.addWidget(container, 0)
    row.addStretch(1)
    return outer, container, inner


def wrap_centered_card(content_layout, max_width=1100, padding=18):
    outer, _card, inner = build_centered_container(max_width=max_width, padding=padding)
    inner.addLayout(content_layout)
    return outer
