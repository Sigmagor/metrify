import pandas as pd
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QComboBox,
    QPushButton, QGroupBox, QListWidget, QGridLayout
)


class DashboardTab(QWidget):
    def __init__(self, df: pd.DataFrame):
        super().__init__()
        self.df = df
        layout = QVBoxLayout()

        kpi_box = QGroupBox("Ключевые метрики")
        kpi_layout = QHBoxLayout()

        self.lbl_plays = QLabel()
        self.lbl_tracks = QLabel()
        self.lbl_artists = QLabel()
        self.lbl_hours = QLabel()

        for lbl in (self.lbl_plays, self.lbl_tracks, self.lbl_artists, self.lbl_hours):
            lbl.setStyleSheet("font-size: 16px; font-weight: bold;")
            kpi_layout.addWidget(lbl)

        kpi_box.setLayout(kpi_layout)
        layout.addWidget(kpi_box)

        filter_layout = QHBoxLayout()
        filter_layout.addWidget(QLabel("Исполнитель:"))
        self.combo_artist = QComboBox()
        artists = (
            sorted(self.df["artist_name"].dropna().unique().tolist())
            if not self.df.empty
            else []
        )
        self.combo_artist.addItems(["Все"] + artists)
        self.combo_artist.currentIndexChanged.connect(self.apply_filter)
        filter_layout.addWidget(self.combo_artist)

        self.btn_refresh = QPushButton("Сбросить")
        self.btn_refresh.clicked.connect(self.reset_filter)
        filter_layout.addWidget(self.btn_refresh)
        filter_layout.addStretch()
        layout.addLayout(filter_layout)

        tops_layout = QGridLayout()

        self.list_artists = self._make_list()
        self.list_tracks = self._make_list()
        self.list_albums = self._make_list()
        self.list_recent = self._make_list()

        tops_layout.addWidget(self._make_group("Топ-10 исполнителей", self.list_artists), 0, 0)
        tops_layout.addWidget(self._make_group("Топ-10 треков", self.list_tracks), 0, 1)
        tops_layout.addWidget(self._make_group("Топ-10 альбомов", self.list_albums), 1, 0)
        tops_layout.addWidget(self._make_group("Последние 10 треков", self.list_recent), 1, 1)

        layout.addLayout(tops_layout)
        self.setLayout(layout)
        self.apply_filter()

    def _make_list(self) -> QListWidget:
        lw = QListWidget()
        lw.setAlternatingRowColors(True)
        lw.setStyleSheet("font-size: 13px;")
        return lw

    def _make_group(self, title: str, widget: QListWidget) -> QGroupBox:
        box = QGroupBox(title)
        box.setStyleSheet("QGroupBox { font-weight: bold; }")
        lay = QVBoxLayout()
        lay.addWidget(widget)
        box.setLayout(lay)
        return box

    def reset_filter(self):
        self.combo_artist.setCurrentIndex(0)
        self.apply_filter()

    def apply_filter(self):
        df = self.df
        artist = self.combo_artist.currentText()
        if artist != "Все" and not df.empty:
            df = df[df["artist_name"] == artist]

        self.update_kpi(df)
        self.fill_tops(df)

    def update_kpi(self, df: pd.DataFrame):
        if df.empty:
            self.lbl_plays.setText("Прослушиваний: 0")
            self.lbl_tracks.setText("Треков: 0")
            self.lbl_artists.setText("Исполнителей: 0")
            self.lbl_hours.setText("Часов: 0.0")
            return

        self.lbl_plays.setText(f"Прослушиваний: {len(df)}")
        self.lbl_tracks.setText(f"Треков: {df['track_id'].nunique()}")
        self.lbl_artists.setText(f"Исполнителей: {df['artist_name'].nunique()}")
        self.lbl_hours.setText(f"Часов: {df['ms_played'].sum() / 3600000:.1f}")

    def fill_tops(self, df: pd.DataFrame):
        self.list_artists.clear()
        self.list_tracks.clear()
        self.list_albums.clear()
        self.list_recent.clear()

        if df.empty:
            for l in (self.list_artists, self.list_tracks, self.list_albums, self.list_recent):
                l.addItem("Нет данных")
            return

        top_artists = df.groupby("artist_name").size().sort_values(ascending=False).head(10)
        for i, (name, count) in enumerate(top_artists.items(), 1):
            self.list_artists.addItem(f"{i}. {name}  ({count})")

        top_tracks = df.groupby(["track_name", "artist_name"]).size().sort_values(ascending=False).head(10)
        for i, ((track, artist), count) in enumerate(top_tracks.items(), 1):
            self.list_tracks.addItem(f"{i}. {track} by {artist}  ({count})")

        top_albums = df.groupby(["album_name", "artist_name"]).size().sort_values(ascending=False).head(10)
        for i, ((album, artist), count) in enumerate(top_albums.items(), 1):
            self.list_albums.addItem(f"{i}. {album} by {artist}  ({count})")

        recent = df.head(10)
        for _, row in recent.iterrows():
            self.list_recent.addItem(f"{row['track_name']} by {row['artist_name']}")
