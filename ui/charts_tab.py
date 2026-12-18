import pandas as pd
from PyQt6.QtWidgets import QWidget, QVBoxLayout, QComboBox, QLabel, QHBoxLayout
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure


class ChartsTab(QWidget):
    def __init__(self, df: pd.DataFrame):
        super().__init__()
        self.df = df
        layout = QVBoxLayout()
        top = QHBoxLayout()
        top.addWidget(QLabel("График:"))
        self.combo = QComboBox()
        self.combo.addItems([
            "Прослушивания по месяцам",
            "Топ-10 исполнителей",
            "Топ-10 треков",
            "Топ-10 альбомов",
            "Распределение по платформам",
            "Причины завершения трека",
        ])
        self.combo.currentIndexChanged.connect(self.redraw)
        top.addWidget(self.combo)
        top.addStretch()
        layout.addLayout(top)

        self.figure = Figure(figsize=(8, 5))
        self.canvas = FigureCanvas(self.figure)
        layout.addWidget(self.canvas)

        self.setLayout(layout)
        self.redraw()

    def redraw(self):
        self.figure.clear()
        ax = self.figure.add_subplot(111)
        idx = self.combo.currentIndex()

        if self.df.empty:
            ax.text(0.5, 0.5, "Нет данных", ha='center', va='center')
            self.canvas.draw()
            return

        if idx == 0:
            d = self.df.copy()
            d['month'] = d['played_at'].dt.to_period('M').astype(str)
            g = d.groupby('month').size()
            g.plot(kind='line', marker='o', ax=ax, color='#1DB954', linewidth=2)
            ax.grid(True, linestyle='--', alpha=0.4)
            ax.set_title("Прослушивания по месяцам")
            ax.set_ylabel("Количество")
            ax.set_xlabel("Месяц")

        elif idx == 1:
            g = self.df.groupby('artist_name').size().sort_values(ascending=False).head(10)
            g.plot(kind='barh', ax=ax, color='#1DB954')
            ax.invert_yaxis()
            ax.set_title("Топ-10 исполнителей")

        elif idx == 2:
            g = self.df.groupby(["track_name", "artist_name"]).size().sort_values(ascending=False).head(10)
            labels = [f"{t} — {a}" for t, a in g.index]
            ax.barh(labels, g.values, color="#1DB954")
            ax.invert_yaxis()
            ax.set_title("Топ-10 треков")

        elif idx == 3:
            g = self.df.groupby(["album_name", "artist_name"]).size().sort_values(ascending=False).head(10)
            labels = [f"{album} — {artist}" for album, artist in g.index]
            ax.barh(labels, g.values, color="#1DB954")
            ax.invert_yaxis()
            ax.set_title("Топ-10 альбомов")

        elif idx == 4:
            g = self.df.groupby("platform_name").size()
            ax.pie(g.values, labels=g.index, autopct="%1.1f%%")
            ax.set_title("Распределение по платформам")

        elif idx == 5:
            g = self.df["reason_end"].value_counts()
            g.plot(kind="bar", ax=ax, color="#1DB954")
            ax.set_title("Причины завершения трека")

        self.figure.tight_layout()
        self.canvas.draw()
