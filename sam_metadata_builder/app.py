"""Main application window and bootstrap logic for the SAM Metadata Builder GUI."""

from __future__ import annotations

import re
import shutil
import sys
from pathlib import Path
from typing import Any, Final, cast

import yaml
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont, QPixmap, QResizeEvent
from PyQt6.QtWidgets import (
    QApplication,
    QCheckBox,
    QFileDialog,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QPushButton,
    QSizePolicy,
    QStatusBar,
    QVBoxLayout,
    QWidget,
)

APP_TITLE: Final[str] = "SAM Metadata Builder"
GUIDE_IMAGE_PATH: Final[Path] = Path(__file__).resolve().parent / "assets" / "example-gallery.png"


class MainWindow(QMainWindow):
    """Primary window for the application.

    The starter implementation displays a centered welcome label. Extend this
    class with additional widgets and layouts as the project evolves.
    """

    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle(APP_TITLE)
        self.selected_image_path: Path | None = None
        self.output_dir_path: Path | None = None
        self._guide_source_pixmap: QPixmap | None = None
        self._build_ui()

    def _build_ui(self) -> None:
        """Create the GUI layout inspired by the provided Figma design."""

        background = QWidget()
        background.setObjectName("AppBackground")

        root_layout = QHBoxLayout(background)
        root_layout.setContentsMargins(32, 24, 32, 24)
        root_layout.setSpacing(24)

        preview_layout = self._build_preview_column()
        form_layout = self._build_form_column()

        root_layout.addLayout(preview_layout, stretch=2)
        root_layout.addLayout(form_layout, stretch=3)

        self._apply_stylesheets()
        self._init_status_bar()
        self.setCentralWidget(background)

    def _build_preview_column(self) -> QVBoxLayout:
        layout = QVBoxLayout()
        layout.setSpacing(16)

        self.preview_label = QLabel("No file selected")
        self.preview_label.setObjectName("PreviewArea")
        self.preview_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.preview_label.setMinimumSize(360, 420)
        self.preview_label.setWordWrap(True)

        self.choose_button = QPushButton("Choose file…")
        self.choose_button.setObjectName("FileButton")
        self.choose_button.setFixedWidth(160)
        self.choose_button.clicked.connect(self._on_choose_file)

        layout.addWidget(self.preview_label, stretch=1)
        layout.addWidget(self.choose_button, alignment=Qt.AlignmentFlag.AlignLeft)

        return layout

    def _build_form_column(self) -> QVBoxLayout:
        layout = QVBoxLayout()
        layout.setSpacing(20)

        title_card, self.title_input = self._make_input_card(
            header="Enter a title…",
            placeholder="Input",
            supporting_text="The title is the main header for all views. Do not use special characters, spaces are okay.",
        )

        description_card, self.description_input = self._make_input_card(
            header="Enter a description…",
            placeholder="Input",
            supporting_text="The description is the multi-line text that appears below the title in the gallery.",
        )

        short_phrase_card, self.short_phrase_input = self._make_input_card(
            header="Enter a short phrase…",
            placeholder="Input",
            supporting_text="A short phrase is a brief text snippet that appears under the title as a caption in the carousel view.",
        )

        layout.addWidget(title_card)
        layout.addWidget(description_card)
        layout.addWidget(short_phrase_card)

        self.carousel_checkbox = QCheckBox(
            "Should this item appear on the home page's carousel?"
        )
        self.carousel_checkbox.setObjectName("CarouselCheckbox")
        self.carousel_checkbox.setChecked(False)
        layout.addWidget(self.carousel_checkbox)

        self.guide_image = QLabel()
        self.guide_image.setObjectName("GuideImage")
        self.guide_image.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.guide_image.setWordWrap(True)
        self.guide_image.setMinimumHeight(220)
        self.guide_image.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Preferred,
        )

        guide_pixmap = self._load_guide_pixmap()
        if guide_pixmap is not None:
            self._set_guide_pixmap(guide_pixmap)
        else:
            self.guide_image.setText("Example gallery preview unavailable.")

        layout.addWidget(self.guide_image)
        layout.addStretch(1)

        controls = QHBoxLayout()
        controls.setSpacing(12)
        controls.addStretch(1)

        self.output_dir_display = QLineEdit()
        self.output_dir_display.setObjectName("DirectoryField")
        self.output_dir_display.setPlaceholderText("Select output directory…")
        self.output_dir_display.setReadOnly(True)

        self.output_dir_button = QPushButton("Choose folder…")
        self.output_dir_button.setObjectName("FolderButton")
        self.output_dir_button.clicked.connect(self._on_choose_output_directory)

        self.create_button = QPushButton("Create metadata")
        self.create_button.setObjectName("CreateButton")
        self.create_button.clicked.connect(self._on_create_metadata)

        controls.addWidget(self.output_dir_display, stretch=2)
        controls.addWidget(self.output_dir_button)
        controls.addWidget(self.create_button)

        layout.addLayout(controls)

        return layout

    def _make_input_card(
        self,
        *,
        header: str,
        placeholder: str,
        supporting_text: str | None,
    ) -> tuple[QFrame, QLineEdit]:
        card = QFrame()
        card.setObjectName("InputCard")

        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(16, 16, 16, 16)
        card_layout.setSpacing(8)

        header_label = QLabel(header)
        header_label.setObjectName("HeaderLabel")

        line_edit = QLineEdit()
        line_edit.setObjectName("InputField")
        line_edit.setPlaceholderText(placeholder)
        line_edit.setClearButtonEnabled(True)

        card_layout.addWidget(header_label)
        card_layout.addWidget(line_edit)

        if supporting_text is not None:
            supporting_label = QLabel(supporting_text)
            supporting_label.setObjectName("SupportingLabel")
            supporting_label.setWordWrap(True)
            supporting_label.setContentsMargins(0, 4, 0, 0)
            card_layout.addWidget(supporting_label)

        return card, line_edit

    def _load_guide_pixmap(self) -> QPixmap | None:
        if not GUIDE_IMAGE_PATH.exists():
            return None

        pixmap = QPixmap(str(GUIDE_IMAGE_PATH))
        if pixmap.isNull():
            return None
        return pixmap

    def _set_guide_pixmap(self, pixmap: QPixmap) -> None:
        self._guide_source_pixmap = pixmap
        self._update_guide_pixmap()

    def _update_guide_pixmap(self) -> None:
        if self._guide_source_pixmap is None or self.guide_image is None:
            return

        available_width = max(1, self.guide_image.width() - 24)
        available_height = max(1, self.guide_image.height() - 24)
        scaled = self._guide_source_pixmap.scaled(
            available_width,
            available_height,
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation,
        )
        self.guide_image.setPixmap(scaled)

    def resizeEvent(self, event: QResizeEvent) -> None:  # type: ignore[override]
        super().resizeEvent(event)
        self._update_guide_pixmap()

    def _apply_stylesheets(self) -> None:
        base_font = QFont()
        base_font.setPointSize(11)
        self.setFont(base_font)

        self.setStyleSheet(
            """
            QWidget#AppBackground {
                background-color: #d9d9df;
            }

            QLabel#PreviewArea {
                background-color: #2f2f35;
                color: #f3f3f6;
                border-radius: 6px;
                padding: 16px;
                font-size: 16px;
            }

            QPushButton#FileButton {
                background-color: #7b4dff;
                color: white;
                border-radius: 20px;
                padding: 8px 18px;
                font-weight: 600;
                border: none;
            }

            QPushButton#FileButton:hover {
                background-color: #6938ef;
            }

            QPushButton#FileButton:pressed {
                background-color: #4f2bbd;
            }

            QFrame#InputCard {
                background-color: #f1e9ff;
                border: 2px solid #c9b5f8;
                border-radius: 12px;
            }

            QLabel#HeaderLabel {
                color: #5b4f78;
                font-weight: 600;
                font-size: 13px;
            }

            QLineEdit#InputField {
                background: transparent;
                border: none;
                border-bottom: 2px solid #b69ef2;
                font-size: 16px;
                padding: 6px 0;
                color: #2d2640;
            }

            QLineEdit#InputField:focus {
                border-bottom-color: #7b4dff;
            }

            QLabel#SupportingLabel {
                color: #7a748c;
                font-size: 12px;
            }

            QLineEdit#DirectoryField {
                background-color: #ffffff;
                border: 1px solid #b6b6c6;
                border-radius: 10px;
                padding: 8px 12px;
                min-width: 220px;
            }

            QPushButton#FolderButton {
                background-color: #ece6ff;
                border-radius: 16px;
                padding: 8px 14px;
                border: 1px solid #c9b5f8;
                color: #5b4f78;
                font-weight: 600;
            }

            QPushButton#FolderButton:hover {
                background-color: #ded3ff;
            }

            QPushButton#CreateButton {
                background-color: #7b4dff;
                color: white;
                border-radius: 20px;
                padding: 10px 22px;
                font-weight: 700;
                border: none;
            }

            QPushButton#CreateButton:hover {
                background-color: #6938ef;
            }

            QPushButton#CreateButton:pressed {
                background-color: #4f2bbd;
            }

            QLabel#GuideImage {
                background-color: #ffffff;
                border: 1px dashed #b6b6c6;
                border-radius: 12px;
                padding: 12px;
                margin-top: 8px;
            }

            QCheckBox#CarouselCheckbox {
                color: #433c5e;
                font-weight: 600;
                padding-left: 4px;
            }

            QCheckBox#CarouselCheckbox::indicator {
                width: 20px;
                height: 20px;
                border-radius: 4px;
                border: 2px solid #7b4dff;
                background: #ffffff;
            }

            QCheckBox#CarouselCheckbox::indicator:checked {
                background: #7b4dff;
            }
            """
        )

    def _init_status_bar(self) -> None:
        status = QStatusBar()
        status.setObjectName("StatusBar")
        self.setStatusBar(status)

    def _show_status(self, message: str, *, error: bool = False) -> None:
        status_bar = self.statusBar()
        if status_bar is None:
            return
        status_bar.setStyleSheet("color: #d64545;" if error else "color: #2d2640;")
        status_bar.showMessage(message, 7000)

    @staticmethod
    def _sanitize_title(title: str) -> str:
        normalized = re.sub(r"[^A-Za-z0-9_-]+", "_", title)
        return normalized.strip("_").lower()

    def _on_choose_file(self) -> None:
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Select an image",
            "",
            "Images (*.png *.jpg *.jpeg *.bmp *.gif);;All Files (*)",
        )

        if not file_path:
            return

        pixmap = QPixmap(file_path)
        if pixmap.isNull():
            self.preview_label.setText("Unable to load file")
            self.preview_label.setPixmap(QPixmap())
            self.selected_image_path = None
            self._show_status("Unable to load the selected file", error=True)
            return

        scaled = pixmap.scaled(
            self.preview_label.size(),
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation,
        )

        self.preview_label.setPixmap(scaled)
        self.preview_label.setText("")
        self.selected_image_path = Path(file_path)
        self._show_status(f"Loaded image: {self.selected_image_path.name}")

    def _on_choose_output_directory(self) -> None:
        directory = QFileDialog.getExistingDirectory(
            self,
            "Select output directory",
            str(self.output_dir_path) if self.output_dir_path else "",
        )

        if not directory:
            return

        self.output_dir_path = Path(directory)
        self.output_dir_display.setText(str(self.output_dir_path))
        self._show_status(f"Output directory set to {self.output_dir_path}")

    def _on_create_metadata(self) -> None:
        title = self.title_input.text().strip()
        description = self.description_input.text().strip()
        short_phrase = self.short_phrase_input.text().strip()

        if not title:
            self._show_status("Please enter a title before creating metadata.", error=True)
            return

        if self.selected_image_path is None:
            self._show_status("Select an image before creating metadata.", error=True)
            return

        if self.output_dir_path is None:
            self._show_status("Choose an output directory before creating metadata.", error=True)
            return

        sanitized_title = self._sanitize_title(title)
        if not sanitized_title:
            self._show_status(
                "Title must contain alphanumeric characters for file naming.",
                error=True,
            )
            return

        images_dir = self.output_dir_path / "images"
        images_dir.mkdir(parents=True, exist_ok=True)

        image_extension = self.selected_image_path.suffix or ".png"
        image_filename = f"{sanitized_title}{image_extension}"
        destination = images_dir / image_filename

        try:
            shutil.copy2(self.selected_image_path, destination)
        except OSError as exc:
            self._show_status(f"Failed to copy image: {exc}", error=True)
            return

        metadata_entry = {
            "title": title,
            "description": description,
            "short_phrase": short_phrase,
            "image": str(Path("images") / image_filename),
            "displayCarousel": self.carousel_checkbox.isChecked(),
            "original_image_filename": self.selected_image_path.name,
        }

        metadata_path = self.output_dir_path / "metadata.yaml"

        existing_entries: list[dict[str, Any]]
        if metadata_path.exists():
            try:
                with metadata_path.open("r", encoding="utf-8") as handle:
                    loaded = yaml.safe_load(handle)
            except (OSError, yaml.YAMLError) as exc:
                self._show_status(f"Failed to read metadata.yaml: {exc}", error=True)
                return

            if loaded is None:
                existing_entries = []
            elif isinstance(loaded, list):
                existing_entries = [cast(dict[str, Any], item) for item in loaded]
            elif isinstance(loaded, dict):
                existing_entries = [cast(dict[str, Any], loaded)]
            else:
                self._show_status(
                    "metadata.yaml has unexpected structure; expected a list of entries.",
                    error=True,
                )
                return
        else:
            existing_entries = []

        existing_entries.append(metadata_entry)

        try:
            with metadata_path.open("w", encoding="utf-8") as handle:
                yaml.safe_dump(existing_entries, handle, sort_keys=False, allow_unicode=True)
        except OSError as exc:
            self._show_status(f"Failed to write metadata.yaml: {exc}", error=True)
            return

        self._show_status(f"Metadata created at {metadata_path}")


def _ensure_app() -> tuple[QApplication, bool]:
    """Return an active :class:`QApplication` and whether we created it."""

    existing_app = QApplication.instance()
    if existing_app is None:
        return QApplication(sys.argv), True
    return cast(QApplication, existing_app), False


def run_app() -> int:
    """Start the Qt event loop and return its exit code."""

    app, owns_instance = _ensure_app()
    window = MainWindow()
    window.show()

    if owns_instance:
        return app.exec()

    # If we did not create the application instance, do not close it.
    return 0
