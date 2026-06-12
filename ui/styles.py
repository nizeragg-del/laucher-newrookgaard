MEDIEVAL_STYLE = """
QWidget {
    color: #e7d6b4;
    font-family: "Segoe UI";
    font-size: 12px;
}

QMainWindow, #windowFrame {
    background: #090a09;
}

#windowFrame {
    border: 1px solid #675034;
}

#titleBar {
    min-height: 58px;
    max-height: 58px;
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #181715, stop:1 #0c0c0b);
    border-bottom: 1px solid #5c462d;
}

#titleLabel {
    color: #d8bd87;
    font-family: Georgia;
    font-size: 22px;
    font-weight: bold;
    letter-spacing: 2px;
}

#subtitleLabel, #mutedText, #dateLabel, #versionLabel, #footerLabel {
    color: #b6a68e;
    font-size: 10px;
}

#titleBtn, #titleBtnClose {
    background: transparent;
    border: none;
    min-width: 46px;
    min-height: 38px;
    color: #b6a68e;
    font-size: 18px;
}

#titleBtn:hover { background: #29251e; }
#titleBtnClose:hover { background: #681515; color: white; }

#sidebar {
    min-width: 248px;
    max-width: 248px;
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #11110f, stop:1 #171512);
    border-right: 1px solid #4d3a25;
}

#navBtn {
    min-height: 48px;
    padding: 4px 16px;
    text-align: left;
    background: #12110f;
    border: 1px solid #29251e;
    border-left: 3px solid #3d3021;
    color: #d8c29b;
    font-family: Georgia;
    font-size: 14px;
}

#navBtn:hover { background: #211b15; border-left-color: #a77838; }
#navBtn:checked {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #651411, stop:1 #35100e);
    border-color: #7b5428;
    border-left: 4px solid #b1813c;
    color: #f1dfbd;
}

#serverStatus, #panel {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #171411, stop:1 #0e0e0c);
    border: 1px solid #5b4329;
}

#sectionTitle {
    color: #e0c393;
    font-family: Georgia;
    font-size: 14px;
}

#statusOnline { color: #69bc46; font-family: Georgia; font-size: 16px; }

#socialBtn {
    min-width: 48px;
    min-height: 48px;
    background: transparent;
    border: none;
}
#socialBtn:hover { background: #2a251d; }

#contentArea { background: #0c0d0c; }
#heroBanner { background: #10110f; }

#newsRow {
    background: rgba(19, 18, 15, 190);
    border-top: 1px solid #33291d;
}
#newsRow:hover { background: #211d17; }
#newsItemTitle { color: #e4c895; font-family: Georgia; font-size: 12px; }
#newsItemDescription { color: #d1c6b4; font-size: 10px; }

#smallButton {
    padding: 4px 12px;
    color: #d6c3a1;
    background: #1b1814;
    border: 1px solid #5b4329;
}
#smallButton:hover { background: #332719; }

#warningTitle { color: #d84935; font-family: Georgia; font-size: 14px; }
#warningText { color: #e2d7c7; font-size: 11px; }

#playButton {
    min-height: 58px;
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #851b16, stop:0.5 #64100e, stop:1 #3d0908);
    border: 3px solid #7e5425;
    color: #e9d09c;
    font-family: Georgia;
    font-size: 27px;
    font-weight: bold;
    letter-spacing: 3px;
}
#playButton:hover { background: #8f2018; border-color: #b17a34; color: white; }
#playButton:pressed { background: #490a08; }
#playButton:disabled { color: #7d6d57; background: #33100e; }

#placeholderTitle { color: #c8a96f; font-family: Georgia; font-size: 26px; }

#footerBar {
    min-height: 38px;
    max-height: 38px;
    background: #11110f;
    border-top: 1px solid #4a3723;
}

QProgressBar {
    min-height: 12px;
    max-height: 12px;
    background: #090a09;
    border: 1px solid #30271c;
}
QProgressBar::chunk {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #8f1c16, stop:1 #ba3327);
    border: 1px solid #7e4d2b;
}

#footerSettings { background: transparent; border: none; min-width: 28px; }
QToolTip { background: #1c1915; color: #ead9b8; border: 1px solid #6a4e2c; }
"""
