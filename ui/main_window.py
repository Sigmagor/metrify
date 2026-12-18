from PyQt6.QtWidgets import QMainWindow, QTabWidget

from models.dataframes import get_plays_df
from ui.charts_tab import ChartsTab
from ui.dashboard_tab import DashboardTab
from ui.import_tab import ImportTab


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Metrify — Metrics for Spotify")
        self.resize(1200, 800)

        self.df = get_plays_df()

        tabs = QTabWidget()
        tabs.addTab(DashboardTab(self.df), "Дэшборд")
        tabs.addTab(ChartsTab(self.df), "Графики")
        tabs.addTab(ImportTab(), "Импорт")

        self.setCentralWidget(tabs)
