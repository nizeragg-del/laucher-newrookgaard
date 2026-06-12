import os
import sys
import subprocess
from pathlib import Path

from PyQt6.QtCore import Qt, QSize, QTimer, QPointF, pyqtSignal
from PyQt6.QtGui import QIcon, QPixmap, QPainter, QColor, QLinearGradient, QBrush, QPen, QFont
from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QGridLayout,
    QPushButton, QLabel, QProgressBar, QScrollArea, QSizePolicy,
    QFrame, QApplication, QButtonGroup,
)

from core.updater import (
    GITHUB_REPO, LAUNCHER_VERSION,
    UpdateCheckWorker, DownloadWorker, parse_release_data,
    is_newer_version, perform_self_update, get_launcher_dir, get_install_dir,
    fetch_latest_installer_url,
)
from ui.assets import pixmap, icon


NAV_ITEMS = [
    ("In\u00EDcio", 0, "home-active"),
    ("Not\u00EDcias", 1, "news"),
    ("Conta", 2, "account"),
    ("Configura\u00E7\u00F5es", 3, "settings"),
    ("Suporte", 4, "support"),
]

SAMPLE_NEWS = [
    ("Bem-vindo ao Novo Rookgaard!", "O servidor est\u00E1 no ar com nova experi\u00EAncia de jogo. Venha fazer parte desta aventura!", "12/06/2026"),
    ("Evento de Dobro de Experi\u00EAncia", "Neste final de semana, ganhe o dobro de XP em todas as \u00E1reas do servidor!", "10/06/2026"),
    ("Atualiza\u00E7\u00E3o 1.0.1 em breve", "Novos itens, corre\u00E7\u00F5es de bugs e melhorias no sistema de quests est\u00E3o chegando.", "08/06/2026"),
]

SAMPLE_WARNINGS = [
    "\u2022 Respeite as regras do servidor para manter a comunidade saud\u00E1vel.",
    "\u2022 O uso de bots, macros ou qualquer automa\u00E7\u00E3o \u00E9 estritamente proibido.",
    "\u2022 D\u00FAvidas? Acesse nosso Discord e fale com a staff.",
    "\u2022 Reporte bugs pelo canal apropriado no Discord.",
]


class ClickableLabel(QLabel):
    clicked = pyqtSignal()

    def mousePressEvent(self, ev):
        self.clicked.emit()
        super().mousePressEvent(ev)


class TitleBar(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("titleBar")
        self.parent = parent
        self.setFixedHeight(48)
        self.setup_ui()

    def setup_ui(self):
        layout = QHBoxLayout(self)
        layout.setContentsMargins(12, 4, 4, 4)
        layout.setSpacing(8)

        icon_lbl = QLabel()
        logo_pm = pixmap("branding", "rookgaard-logo.png")
        if logo_pm and not logo_pm.isNull():
            icon_lbl.setPixmap(logo_pm.scaledToHeight(36, Qt.TransformationMode.SmoothTransformation))
        else:
            icon_lbl.setText("\u2694\uFE0F")
            icon_lbl.setStyleSheet("font-size: 20px; color: #c49a3a;")
        layout.addWidget(icon_lbl)

        title_lbl = QLabel("ROOKGAARD")
        title_lbl.setObjectName("titleLabel")
        layout.addWidget(title_lbl)

        subtitle_lbl = QLabel("Tibia Rookgaard Server")
        subtitle_lbl.setObjectName("subtitleLabel")
        layout.addWidget(subtitle_lbl)

        layout.addStretch()

        btn_settings = QPushButton("\u2699\uFE0F")
        btn_settings.setObjectName("titleBtn")
        btn_settings.setToolTip("Configura\u00E7\u00F5es")
        layout.addWidget(btn_settings)

        btn_min = QPushButton("\u2500")
        btn_min.setObjectName("titleBtn")
        btn_min.setToolTip("Minimizar")
        btn_min.clicked.connect(self.window().showMinimized)
        layout.addWidget(btn_min)

        btn_close = QPushButton("\u2715")
        btn_close.setObjectName("titleBtnClose")
        btn_close.setToolTip("Fechar")
        btn_close.clicked.connect(self.window().close)
        layout.addWidget(btn_close)

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.drag_pos = event.globalPosition().toPoint()
            event.accept()

    def mouseMoveEvent(self, event):
        if event.buttons() == Qt.MouseButton.LeftButton and self.parent:
            delta = event.globalPosition().toPoint() - self.drag_pos
            self.parent.move(self.parent.pos() + delta)
            self.drag_pos = event.globalPosition().toPoint()
            event.accept()


class Sidebar(QWidget):
    navChanged = pyqtSignal(int)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("sidebar")
        self.setFixedWidth(200)
        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        logo_container = QWidget()
        logo_container.setStyleSheet("padding: 20px 12px 12px 12px;")
        logo_layout = QVBoxLayout(logo_container)
        logo_layout.setContentsMargins(0, 0, 0, 0)
        logo_layout.setSpacing(4)
        logo_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        shield_lbl = QLabel()
        shield_pm = pixmap("branding", "rookgaard-logo.png")
        if shield_pm and not shield_pm.isNull():
            shield_lbl.setPixmap(shield_pm.scaled(100, 80, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation))
        else:
            shield_lbl.setText("\uD83D\uDEE1\uFE0F")
            shield_lbl.setStyleSheet("font-size: 48px; color: #c49a3a;")
        shield_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        logo_layout.addWidget(shield_lbl)

        logo_lbl = QLabel("ROOKGAARD")
        logo_lbl.setObjectName("sidebarLogo")
        logo_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        logo_layout.addWidget(logo_lbl)

        layout.addWidget(logo_container)

        sep = QFrame()
        sep.setObjectName("sidebarSep")
        sep.setFrameShape(QFrame.Shape.HLine)
        layout.addWidget(sep)

        self.btn_group = QButtonGroup(self)
        self.btn_group.setExclusive(True)
        self.buttons = []

        for text, idx, asset_name in NAV_ITEMS:
            btn = QPushButton()
            btn.setObjectName("navBtn")
            btn.setCheckable(True)
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.setMinimumHeight(48)
            self.btn_group.addButton(btn, idx)
            self.buttons.append(btn)

            btn_layout = QHBoxLayout(btn)
            btn_layout.setContentsMargins(16, 8, 16, 8)
            btn_layout.setSpacing(10)

            icon_lbl = QLabel()
            icon_pm = pixmap("menu", f"{asset_name}.png")
            if icon_pm and not icon_pm.isNull():
                icon_lbl.setPixmap(icon_pm.scaledToHeight(28, Qt.TransformationMode.SmoothTransformation))
            else:
                icon_lbl.setText(["\u2694\uFE0F", "\uD83D\uDCF0", "\uD83D\uDC64", "\u2699\uFE0F", "\uD83C\uDF81"][idx])
                icon_lbl.setStyleSheet("font-size: 16px;")
            btn_layout.addWidget(icon_lbl)

            text_lbl = QLabel(text)
            text_lbl.setStyleSheet("color: inherit; font-size: 13px; background: transparent;")
            btn_layout.addWidget(text_lbl)
            btn_layout.addStretch()

            layout.addWidget(btn)

        self.buttons[0].setChecked(True)
        self.btn_group.idClicked.connect(self.navChanged.emit)

        layout.addStretch()

        sep2 = QFrame()
        sep2.setObjectName("sidebarSep")
        sep2.setFrameShape(QFrame.Shape.HLine)
        layout.addWidget(sep2)

        social_layout = QHBoxLayout()
        social_layout.setContentsMargins(12, 8, 12, 16)
        social_layout.setSpacing(4)

        for name, tip in [("discord", "Discord"), ("website", "Site"), ("facebook", "Facebook")]:
            btn = QPushButton()
            btn.setObjectName("socialBtn")
            btn.setToolTip(tip)
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.setFixedSize(40, 40)
            social_pm = pixmap("social", f"{name}.png")
            if social_pm and not social_pm.isNull():
                btn.setIcon(QIcon(social_pm))
                btn.setIconSize(QSize(28, 28))
            else:
                btn.setText(["\uD83D\uDCAC", "\uD83D\uDD17", "\uD83D\uDCE0"][["discord", "website", "facebook"].index(name)])
            social_layout.addWidget(btn)

        layout.addLayout(social_layout)


class BannerWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("bannerWidget")
        self.setFixedHeight(180)
        self.setup_ui()

    def setup_ui(self):
        layout = QHBoxLayout(self)
        layout.setContentsMargins(24, 16, 24, 16)

        left = QVBoxLayout()
        left.setSpacing(8)

        title_lbl = QLabel("ROOKGAARD")
        title_lbl.setObjectName("bannerTitle")
        left.addWidget(title_lbl)

        subtitle_lbl = QLabel("\"O come\u00E7o da sua lenda\"")
        subtitle_lbl.setObjectName("bannerSubtitle")
        left.addWidget(subtitle_lbl)

        desc_lbl = QLabel("Tibia Rookgaard Server \u2022 RPG Medieval \u2022 Aventura \u00C9pica")
        desc_lbl.setStyleSheet("color: #5a4e3a; font-size: 11px;")
        left.addWidget(desc_lbl)

        layout.addLayout(left)
        layout.addStretch()

        right = QVBoxLayout()
        right.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)

        shield_big = QLabel()
        sword_shield_pm = pixmap("decorations", "crossed-swords-shield.png")
        if sword_shield_pm and not sword_shield_pm.isNull():
            shield_big.setPixmap(sword_shield_pm.scaledToHeight(90, Qt.TransformationMode.SmoothTransformation))
        else:
            shield_big.setText("\uD83D\uDEE1\uFE0F")
            shield_big.setStyleSheet("font-size: 72px; color: #c49a3a;")
        shield_big.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        right.addWidget(shield_big)

        layout.addLayout(right)

    def paintEvent(self, event):
        super().paintEvent(event)
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)

        bg_pm = pixmap("backgrounds", "rookgaard-village-banner.png")
        if bg_pm and not bg_pm.isNull():
            scaled = bg_pm.scaled(self.width(), self.height(), Qt.AspectRatioMode.KeepAspectRatioByExpanding, Qt.TransformationMode.SmoothTransformation)
            x = (scaled.width() - self.width()) // 2
            y = (scaled.height() - self.height()) // 2
            p.drawPixmap(0, 0, scaled, x, y, self.width(), self.height())

        overlay = QColor(0, 0, 0, 140)
        p.fillRect(self.rect(), overlay)

        pen = QPen(QColor("#4a3520"), 1)
        p.setPen(pen)
        p.drawRect(self.rect().adjusted(0, 0, -1, -1))

        p.setPen(QPen(QColor("#6b4f2a"), 1))
        c = 20
        r = self.rect()
        p.drawLine(r.left() + c, r.top(), r.left() + c, r.top() + 8)
        p.drawLine(r.left(), r.top() + c, r.left() + 8, r.top() + c)
        p.drawLine(r.right() - c, r.top(), r.right() - c, r.top() + 8)
        p.drawLine(r.right(), r.top() + c, r.right() - 8, r.top() + c)


class StatusCard(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("statusCard")
        self.setFixedWidth(200)
        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(8)

        status_pm = pixmap("components", "server-status.png")
        if status_pm and not status_pm.isNull():
            status_lbl = QLabel()
            status_lbl.setPixmap(status_pm.scaledToWidth(168, Qt.TransformationMode.SmoothTransformation))
            status_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
            layout.addWidget(status_lbl)
        else:
            title = QLabel("STATUS DO SERVIDOR")
            title.setObjectName("statusTitle")
            layout.addWidget(title)

            status_row = QHBoxLayout()
            dot = QLabel("\u25CF")
            dot.setObjectName("statusDot")
            status_row.addWidget(dot)
            online = QLabel("Online")
            online.setObjectName("statusOnline")
            status_row.addWidget(online)
            status_row.addStretch()
            layout.addLayout(status_row)

        players_label = QLabel("Jogadores Online")
        players_label.setObjectName("statusPlayers")
        layout.addWidget(players_label)

        count = QLabel("124")
        count.setObjectName("statusCount")
        layout.addWidget(count)

        ping_label = QLabel("Ping: 32ms \u2022 Uptime: 99.8%")
        ping_label.setStyleSheet("color: #5a4e3a; font-size: 10px;")
        layout.addWidget(ping_label)


class NewsCard(QWidget):
    def __init__(self, title, desc, date, parent=None):
        super().__init__(parent)
        self.setObjectName("newsCard")
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(10, 8, 10, 8)
        layout.setSpacing(10)

        thumb = QLabel("\uD83D\uDCDC")
        thumb.setStyleSheet("font-size: 28px; color: #6b4f2a;")
        layout.addWidget(thumb)

        text_layout = QVBoxLayout()
        text_layout.setSpacing(2)

        t = QLabel(title)
        t.setObjectName("newsItemTitle")
        t.setWordWrap(True)
        text_layout.addWidget(t)

        d = QLabel(desc)
        d.setObjectName("newsItemDesc")
        d.setWordWrap(True)
        text_layout.addWidget(d)

        date_lbl = QLabel(date)
        date_lbl.setObjectName("newsItemDate")
        text_layout.addWidget(date_lbl)

        layout.addLayout(text_layout, 1)


class WarningList(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("panelCard")
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 12, 16, 12)
        layout.setSpacing(6)

        title = QLabel("\u26A0\uFE0F  Avisos")
        title.setObjectName("warningTitle")
        layout.addWidget(title)

        for w in SAMPLE_WARNINGS:
            lbl = QLabel(w)
            lbl.setObjectName("warningItem")
            lbl.setWordWrap(True)
            layout.addWidget(lbl)


class FooterBar(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("footerBar")
        self.setFixedHeight(36)
        self.setup_ui()

    def setup_ui(self):
        layout = QHBoxLayout(self)
        layout.setContentsMargins(12, 4, 12, 4)
        layout.setSpacing(8)

        self.progress = QProgressBar()
        self.progress.setMinimum(0)
        self.progress.setMaximum(100)
        self.progress.setValue(0)
        self.progress.setFixedWidth(200)

        progress_pm = pixmap("components", "progress-bar.png")
        if progress_pm and not progress_pm.isNull():
            self.progress.setFixedHeight(37)

        layout.addWidget(self.progress)

        self.status_label = QLabel("Pronto")
        self.status_label.setObjectName("footerLabel")
        layout.addWidget(self.status_label)

        layout.addStretch()

        self.version_label = QLabel(f"v{LAUNCHER_VERSION}")
        self.version_label.setObjectName("versionLabel")
        layout.addWidget(self.version_label)


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("New Rookgaard Launcher")
        self.setFixedSize(1280, 720)
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, False)

        self.current_page = 0
        self.update_data = None
        self.latest_version = LAUNCHER_VERSION
        self.client_installer_url = None
        self.is_installing = False

        self.setup_ui()
        self.check_updates()

    def setup_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QVBoxLayout(central)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        self.title_bar = TitleBar(self)
        main_layout.addWidget(self.title_bar)

        body = QHBoxLayout()
        body.setContentsMargins(0, 0, 0, 0)
        body.setSpacing(0)

        self.sidebar = Sidebar()
        self.sidebar.navChanged.connect(self.on_nav_changed)
        body.addWidget(self.sidebar)

        self.content_area = QWidget()
        self.content_area.setObjectName("contentArea")
        content_layout = QVBoxLayout(self.content_area)
        content_layout.setContentsMargins(16, 12, 16, 12)
        content_layout.setSpacing(12)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setObjectName("scrollArea")
        scroll_widget = QWidget()
        self.scroll_layout = QVBoxLayout(scroll_widget)
        self.scroll_layout.setContentsMargins(0, 0, 0, 0)
        self.scroll_layout.setSpacing(12)
        scroll.setWidget(scroll_widget)

        self.build_home_page()

        content_layout.addWidget(scroll, 1)
        body.addWidget(self.content_area, 1)

        main_layout.addLayout(body, 1)

        self.footer = FooterBar()
        main_layout.addWidget(self.footer)

    def build_home_page(self):
        self.clear_layout(self.scroll_layout)

        banner = BannerWidget()
        self.scroll_layout.addWidget(banner)

        mid_row = QHBoxLayout()
        mid_row.setSpacing(12)

        status_card = StatusCard()
        mid_row.addWidget(status_card)

        news_widget = QWidget()
        news_widget.setObjectName("panelCard")
        news_layout = QVBoxLayout(news_widget)
        news_layout.setContentsMargins(16, 12, 16, 12)
        news_layout.setSpacing(8)

        news_header = QHBoxLayout()
        news_title = QLabel("\uD83D\uDCF0  \u00DAltimas Not\u00EDcias")
        news_title.setObjectName("newsTitle")
        news_header.addWidget(news_title)
        news_header.addStretch()

        view_all = QPushButton()
        view_all_pm = pixmap("buttons", "view-all.png")
        if view_all_pm and not view_all_pm.isNull():
            view_all.setIcon(QIcon(view_all_pm))
            view_all.setIconSize(QSize(100, 28))
            view_all.setFixedSize(110, 32)
        else:
            view_all.setText("Ver todas")
        view_all.setObjectName("btnViewAll")
        view_all.setCursor(Qt.CursorShape.PointingHandCursor)
        news_header.addWidget(view_all)
        news_layout.addLayout(news_header)

        for title, desc, date in SAMPLE_NEWS:
            card = NewsCard(title, desc, date)
            news_layout.addWidget(card)

        mid_row.addWidget(news_widget, 1)
        self.scroll_layout.addLayout(mid_row)

        warnings = WarningList()
        self.scroll_layout.addWidget(warnings)

        btn_row = QHBoxLayout()
        btn_row.addStretch()

        self.btn_jogar = QPushButton()
        play_pm = pixmap("buttons", "play.png")
        if play_pm and not play_pm.isNull():
            self.btn_jogar.setIcon(QIcon(play_pm))
            self.btn_jogar.setIconSize(QSize(151, 47))
            self.btn_jogar.setFixedSize(161, 55)
            self.btn_jogar.setStyleSheet("background: transparent; border: none;")
        else:
            self.btn_jogar.setText("  JOGAR  ")
            self.btn_jogar.setObjectName("btnJogar")
        self.btn_jogar.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_jogar.clicked.connect(self.on_jogar_clicked)
        btn_row.addWidget(self.btn_jogar)
        btn_row.addStretch()

        self.scroll_layout.addLayout(btn_row)
        self.scroll_layout.addStretch()

    def clear_layout(self, layout):
        while layout.count():
            item = layout.takeAt(0)
            widget = item.widget()
            if widget:
                widget.deleteLater()
            elif item.layout():
                self.clear_layout(item.layout())

    def on_nav_changed(self, idx):
        self.current_page = idx
        if idx == 0:
            self.build_home_page()
        else:
            self.build_placeholder(idx)

    def build_placeholder(self, idx):
        self.clear_layout(self.scroll_layout)
        names = ["In\u00EDcio", "Not\u00EDcias", "Conta", "Configura\u00E7\u00F5es", "Suporte"]
        lbl = QLabel(f"P\u00E1gina: {names[idx] if idx < len(names) else '?'}")
        lbl.setStyleSheet("color: #5a4e3a; font-size: 18px;")
        lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.scroll_layout.addWidget(lbl)
        self.scroll_layout.addStretch()

    def on_jogar_clicked(self):
        if self.is_installing:
            return

        install_dir = get_install_dir()
        client_exe = install_dir / "otclient.exe"

        if client_exe.exists():
            self.footer.status_label.setText("Iniciando o cliente...")
            QTimer.singleShot(200, lambda: self._launch_client(str(client_exe)))
        elif self.client_installer_url:
            self._download_and_install_client()
        else:
            self.footer.status_label.setText("Buscando instalador...")
            self.footer.progress.setRange(0, 0)
            QTimer.singleShot(100, self._fetch_and_install)

    def _fetch_and_install(self):
        url = fetch_latest_installer_url()
        if url:
            self.client_installer_url = url
            self._download_and_install_client()
        else:
            self.footer.progress.setRange(0, 100)
            self.footer.progress.setValue(0)
            self.footer.status_label.setText("Erro: sem conex\u00E3o com GitHub. Verifique internet.")

    def _launch_client(self, exe_path):
        try:
            subprocess.Popen([exe_path], cwd=str(Path(exe_path).parent))
        except Exception as e:
            self.footer.status_label.setText(f"Erro: {e}")

    def _download_and_install_client(self):
        self.is_installing = True
        self.btn_jogar.setEnabled(False)
        self.btn_jogar.setIcon(QIcon())
        self.btn_jogar.setText("INSTALANDO...")
        self.btn_jogar.setStyleSheet("color: #e8dcc8; font-size: 16px; font-weight: bold;")
        self.footer.status_label.setText("Baixando o cliente...")

        installer_dir = get_launcher_dir()
        dest = installer_dir / "NewRookgaard-Client-Setup.exe"

        self.install_downloader = DownloadWorker(self.client_installer_url, str(dest))
        self.install_downloader.progress.connect(self._on_install_progress)
        self.install_downloader.finished.connect(self._on_install_downloaded)
        self.install_downloader.error.connect(self._on_install_error)
        self.install_downloader.start()

    def _on_install_progress(self, pct):
        self.footer.progress.setValue(pct)
        self.footer.status_label.setText(f"Baixando cliente... {pct}%")

    def _on_install_downloaded(self, path):
        self.footer.status_label.setText("Instalando cliente...")
        self.footer.progress.setRange(0, 0)
        QTimer.singleShot(500, lambda: self._run_installer(path))

    def _run_installer(self, installer_path):
        try:
            install_dir = get_install_dir()
            install_dir.mkdir(parents=True, exist_ok=True)

            subprocess.Popen(
                [installer_path, "/VERYSILENT", "/SUPPRESSMSGBOXES", "/NORESTART",
                 f"/DIR={install_dir}"],
                cwd=str(install_dir),
            ).wait()

            self.footer.progress.setRange(0, 100)
            self.footer.progress.setValue(100)
            self.footer.status_label.setText("Instala\u00E7\u00E3o conclu\u00EDda!")
            self.btn_jogar.setText("")
            self.btn_jogar.setStyleSheet("background: transparent; border: none;")
            play_pm = pixmap("buttons", "play.png")
            if play_pm and not play_pm.isNull():
                self.btn_jogar.setIcon(QIcon(play_pm))
                self.btn_jogar.setIconSize(QSize(151, 47))
                self.btn_jogar.setFixedSize(161, 55)
            else:
                self.btn_jogar.setText("  JOGAR  ")
                self.btn_jogar.setObjectName("btnJogar")
            self.btn_jogar.setEnabled(True)
            self.is_installing = False

            client_exe = install_dir / "otclient.exe"
            if client_exe.exists():
                QTimer.singleShot(500, lambda: self._launch_client(str(client_exe)))
        except Exception as e:
            self._on_install_error(str(e))

    def _on_install_error(self, err):
        self.footer.status_label.setText(f"Erro na instala\u00E7\u00E3o: {err}")
        self.footer.progress.setRange(0, 100)
        self.footer.progress.setValue(0)
        self.btn_jogar.setText("")
        self.btn_jogar.setStyleSheet("background: transparent; border: none;")
        play_pm = pixmap("buttons", "play.png")
        if play_pm and not play_pm.isNull():
            self.btn_jogar.setIcon(QIcon(play_pm))
            self.btn_jogar.setIconSize(QSize(151, 47))
            self.btn_jogar.setFixedSize(161, 55)
        else:
            self.btn_jogar.setText("  JOGAR  ")
            self.btn_jogar.setObjectName("btnJogar")
        self.btn_jogar.setEnabled(True)
        self.is_installing = False

    def check_updates(self):
        self.footer.status_label.setText("Verificando atualiza\u00E7\u00F5es...")
        self.footer.progress.setRange(0, 0)
        self.checker = UpdateCheckWorker()
        self.checker.finished.connect(self.on_update_check_done)
        self.checker.error.connect(self.on_update_check_error)
        self.checker.start()

    def on_update_check_done(self, data):
        self.footer.progress.setRange(0, 100)
        self.footer.progress.setValue(0)

        tag, launcher_url, installer_url = parse_release_data(data)
        self.latest_version = tag
        self.client_installer_url = installer_url

        if launcher_url and is_newer_version(tag):
            self.footer.status_label.setText(f"Nova vers\u00E3o v{tag} dispon\u00EDvel! Atualizando...")
            self.download_and_update_launcher(launcher_url)
        else:
            self.footer.status_label.setText(f"Pronto \u2014 v{LAUNCHER_VERSION}")

    def on_update_check_error(self, err):
        self.footer.progress.setRange(0, 100)
        self.footer.progress.setValue(0)
        self.footer.status_label.setText(f"Pronto (offline) \u2014 v{LAUNCHER_VERSION}")

    def download_and_update_launcher(self, url):
        launcher_dir = get_launcher_dir()
        dest = launcher_dir / "launcher_new.exe"

        self.downloader = DownloadWorker(url, str(dest))
        self.downloader.progress.connect(self.footer.progress.setValue)
        self.downloader.finished.connect(self._on_self_update_downloaded)
        self.downloader.error.connect(lambda e: self.footer.status_label.setText(f"Erro no update: {e}"))
        self.downloader.start()

    def _on_self_update_downloaded(self, path):
        self.footer.status_label.setText("Aplicando atualiza\u00E7\u00E3o...")
        perform_self_update(path)
