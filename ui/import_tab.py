import csv

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QPushButton, QLabel, QFileDialog, QMessageBox
)

from db.queries import insert_imported_file, insert_plays_bulk


class ImportTab(QWidget):
    def __init__(self):
        super().__init__()
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()

        self.lbl = QLabel("Импорт прослушиваний из CSV-файла")
        self.lbl.setStyleSheet("font-size: 14px; font-weight: bold;")
        layout.addWidget(self.lbl)

        self.btn_select = QPushButton("Выбрать CSV и импортировать")
        self.btn_select.clicked.connect(self.import_csv)
        layout.addWidget(self.btn_select)

        self.status = QLabel("")
        layout.addWidget(self.status)

        layout.addStretch()
        self.setLayout(layout)

    def import_csv(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Открыть CSV", "", "CSV files (*.csv)"
        )
        if not path:
            return

        try:
            with open(path, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                rows = list(reader)

            if not rows:
                QMessageBox.warning(self, "Ошибка", "Файл пуст")
                return

            filename = path.split('/')[-1]
            file_id = insert_imported_file(filename, len(rows), len(rows))
            if not file_id:
                QMessageBox.critical(self, "Ошибка", "Не удалось создать запись imported_files")
                return

            inserted = insert_plays_bulk(rows, file_id)
            self.status.setText(f"Импортировано прослушиваний: {inserted} (file_id={file_id})")
            QMessageBox.information(self, "Готово", f"Импортировано записей: {inserted}")

        except Exception as e:
            QMessageBox.critical(self, "Ошибка", str(e))
            self.status.setText(f"Ошибка: {e}")
