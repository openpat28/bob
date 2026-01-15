#!/usr/bin/env python3
import sys, os, glob, json, re, shutil, platform
from datetime import datetime
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QTextEdit, QVBoxLayout, QHBoxLayout,
    QPushButton, QToolBar, QWidget, QAction, QMessageBox, QTreeWidget,
    QTreeWidgetItem, QSplitter, QLabel, QDialog, QLineEdit,
    QCheckBox, QFileDialog, QInputDialog, QMenu, QDialogButtonBox
)
from PyQt5.QtGui import QFont, QTextCharFormat, QColor, QTextCursor, QTextDocument
from PyQt5.QtCore import Qt

# ----------------------------------------------------- GESTIONNAIRE DE CONFIGURATION
class ConfigManager:
    """Gère la configuration de l'application (chemin des archives, etc.)"""
    
    def __init__(self):
        self.config_file = self.get_config_file_path()
        self.config = self.load()
    
    def get_config_file_path(self):
        """Retourne le chemin du fichier de configuration"""
        if platform.system() == "Windows":
            config_dir = os.path.join(os.environ.get('APPDATA', os.path.expanduser("~")), "Antixscribe")
        else:
            config_dir = os.path.expanduser("~/.antixscribe")
        
        os.makedirs(config_dir, exist_ok=True)
        return os.path.join(config_dir, "config.json")
    
    def get_default_archives_path(self):
        """Retourne le chemin par défaut des archives"""
        if platform.system() == "Windows":
            base = os.path.join(os.environ.get('APPDATA', os.path.expanduser("~")), "Antixscribe")
        else:
            base = os.path.expanduser("~/.antixscribe")
        return os.path.join(base, "archives")
    
    def load(self):
        """Charge la configuration depuis le fichier"""
        if os.path.exists(self.config_file):
            try:
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception as e:
                print(f"Erreur chargement config: {e}")
        
        # Configuration par défaut
        return {
            "archives_path": self.get_default_archives_path(),
            "last_theme": "clair"
        }
    
    def save(self):
        """Sauvegarde la configuration"""
        try:
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(self.config, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"Erreur sauvegarde config: {e}")
    
    def get_archives_path(self):
        """Retourne le chemin des archives configuré"""
        return self.config.get("archives_path", self.get_default_archives_path())
    
    def set_archives_path(self, path):
        """Définit le chemin des archives"""
        self.config["archives_path"] = path
        self.save()

# ----------------------------------------------------- DIALOGUE DE CONFIGURATION DU CHEMIN
class PathConfigDialog(QDialog):
    """Dialogue pour configurer le chemin des archives"""
    
    def __init__(self, parent, current_path):
        super().__init__(parent)
        self.current_path = current_path
        self.new_path = None
        self.move_files = False
        self.setup_ui()
    
    def setup_ui(self):
        self.setWindowTitle("Configuration du chemin des archives")
        self.setMinimumWidth(500)
        
        layout = QVBoxLayout(self)
        
        # Chemin actuel
        layout.addWidget(QLabel("<b>Chemin actuel :</b>"))
        self.current_label = QLabel(self.current_path)
        self.current_label.setWordWrap(True)
        self.current_label.setStyleSheet("padding: 5px; background: #f0f0f0; border-radius: 3px;")
        layout.addWidget(self.current_label)
        
        layout.addSpacing(10)
        
        # Nouveau chemin
        layout.addWidget(QLabel("<b>Nouveau chemin :</b>"))
        
        path_layout = QHBoxLayout()
        self.path_edit = QLineEdit(self.current_path)
        self.path_edit.setReadOnly(True)
        path_layout.addWidget(self.path_edit)
        
        browse_btn = QPushButton("Parcourir...")
        browse_btn.clicked.connect(self.browse_path)
        path_layout.addWidget(browse_btn)
        
        layout.addLayout(path_layout)
        
        layout.addSpacing(10)
        
        # Option de déplacement
        self.move_checkbox = QCheckBox("Déplacer les fichiers existants vers le nouveau chemin")
        self.move_checkbox.setChecked(True)
        layout.addWidget(self.move_checkbox)
        
        # Info
        info = QLabel("ℹ️ Si vous ne déplacez pas les fichiers, l'application utilisera "
                     "le nouveau dossier (vide au départ).")
        info.setWordWrap(True)
        info.setStyleSheet("color: #666; font-size: 10px; padding: 10px;")
        layout.addWidget(info)
        
        layout.addSpacing(10)
        
        # Boutons
        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)
    
    def browse_path(self):
        """Ouvre un dialogue pour sélectionner le dossier"""
        path = QFileDialog.getExistingDirectory(
            self,
            "Sélectionner le dossier d'archives",
            os.path.dirname(self.current_path)
        )
        
        if path:
            self.path_edit.setText(path)
    
    def accept(self):
        """Validation du dialogue"""
        new_base = self.path_edit.text()
        
        if not new_base:
            QMessageBox.warning(self, "Erreur", "Veuillez sélectionner un chemin.")
            return
        
        # Le nouveau chemin complet des archives
        self.new_path = new_base if os.path.basename(new_base) == "archives" else os.path.join(new_base, "archives")
        self.move_files = self.move_checkbox.isChecked()
        
        super().accept()

# ----------------------------------------------------- LOGIQUE ARCHIVE
class ArchiveOrganizer:
    def __init__(self, base_path):
        self.base_path = base_path
        self.org_file = os.path.join(base_path, "organization.json")
        self.data = self.load()

    def get_default_structure(self):
        """Structure par défaut avec encodage correct"""
        return {
            "armoires": {
                "Éditoriaux": ["Général"],
                "Spiritualité": ["Général"],
                "Textes": ["Général"]
            },
            "fichiers": {}
        }

    def load(self):
        """Chargement avec gestion d'erreurs explicite"""
        if os.path.exists(self.org_file):
            try:
                with open(self.org_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    if "armoires" in data and "fichiers" in data:
                        return data
            except (FileNotFoundError, json.JSONDecodeError, IOError) as e:
                print(f"Erreur de chargement: {e}")
        
        return self.get_default_structure()

    def save(self):
        """Sauvegarde avec gestion d'erreurs"""
        try:
            os.makedirs(os.path.dirname(self.org_file), exist_ok=True)
            temp_file = self.org_file + ".tmp"
            with open(temp_file, 'w', encoding='utf-8') as f:
                json.dump(self.data, f, indent=2, ensure_ascii=False)
            
            if os.path.exists(self.org_file):
                os.replace(temp_file, self.org_file)
            else:
                os.rename(temp_file, self.org_file)
        except IOError as e:
            print(f"Erreur de sauvegarde: {e}")

    def get_file_location(self, fp):
        filename = os.path.basename(fp)
        loc = self.data.get("fichiers", {}).get(filename)
        return (loc.get("armoire"), loc.get("etagere")) if loc else (None, None)

    def rename_armoire(self, old, new):
        if old in self.data["armoires"] and new:
            self.data["armoires"][new] = self.data["armoires"].pop(old)
            for f in self.data["fichiers"].values():
                if f["armoire"] == old: 
                    f["armoire"] = new
            self.save()
            return True
        return False

    def rename_etagere(self, arm, old, new):
        if arm in self.data["armoires"] and new:
            etags = self.data["armoires"][arm]
            if old in etags:
                etags[etags.index(old)] = new
                for f in self.data["fichiers"].values():
                    if f["armoire"] == arm and f["etagere"] == old: 
                        f["etagere"] = new
                self.save()
                return True
        return False

    def set_file_location(self, fp, arm, etag):
        self.data["fichiers"][os.path.basename(fp)] = {"armoire": arm, "etagere": etag}
        self.save()

# ----------------------------------------------------- APP PRINCIPALE
class WriterApp(QMainWindow):
    def __init__(self):
        super().__init__()
        
        # Gestionnaire de configuration
        self.config_manager = ConfigManager()
        
        # Initialisation du chemin des archives
        self.apath = self.config_manager.get_archives_path()
        os.makedirs(self.apath, exist_ok=True)
        
        self.organizer = ArchiveOrganizer(self.apath)
        self.search_active = False
        self.search_keywords = []
        self.search_results_data = {}
        self._occurrence_cursors = []
        self._current_occ_idx = -1
        self.sombre = False
        
        self.setup_ui()
        self.refresh_tree()
        
        # Afficher le chemin au démarrage
        self.statusBar().showMessage(f"Archives : {self.apath}")

    def setup_ui(self):
        self.setWindowTitle("Explorateur d'Archives")
        
        # Arborescence
        self.tree = QTreeWidget()
        self.tree.setHeaderHidden(True)
        self.tree.setContextMenuPolicy(Qt.CustomContextMenu)
        self.tree.customContextMenuRequested.connect(self.show_context_menu)
        self.tree.itemClicked.connect(self.on_item_clicked)
        self.tree.itemDoubleClicked.connect(self.on_item_double_clicked)

        # Éditeur
        self.ed = QTextEdit()
        self.ed.setReadOnly(True)
        if platform.system() == "Windows":
            self.ed.setFont(QFont("Georgia", 11))
        else:
            self.ed.setFont(QFont("Noto Serif", 13))

        # Barre d'outils
        tb = self.addToolBar("Outils")
        
        self.act_search = QAction("🔍 Chercher", self)
        self.act_search.triggered.connect(self.open_search)
        
        self.act_clear = QAction("✖ Quitter recherche", self)
        self.act_clear.triggered.connect(self.clear_search)
        self.act_clear.setVisible(False)
        
        self.act_expand = QAction("↕ Déplier/Replier", self)
        self.act_expand.triggered.connect(self.toggle_expand_all)
        
        self.act_path = QAction("📁 Chemin archives", self)
        self.act_path.triggered.connect(self.configure_path)
        
        self.act_backup = QAction("📦 Sauvegarde", self)
        self.act_backup.triggered.connect(self.quick_backup)
        
        self.act_theme = QAction("🌙 Thème", self)
        self.act_theme.triggered.connect(self.toggle_theme)
        
        for a in [self.act_search, self.act_clear, self.act_expand, self.act_path, self.act_backup, self.act_theme]:
            tb.addAction(a)

        # Layout
        self.sp = QSplitter(Qt.Horizontal)
        self.sp.addWidget(self.tree)
        self.sp.addWidget(self.ed)
        self.sp.setStretchFactor(1, 3)
        self.setCentralWidget(self.sp)
        
        # Barre de statut
        self.statusBar().showMessage("Prêt")

    def configure_path(self):
        """Ouvre le dialogue de configuration du chemin"""
        dialog = PathConfigDialog(self, self.apath)
        
        if dialog.exec_() == QDialog.Accepted:
            new_path = dialog.new_path
            move_files = dialog.move_files
            
            if new_path == self.apath:
                QMessageBox.information(self, "Info", "Le chemin n'a pas changé.")
                return
            
            # Créer le nouveau dossier
            try:
                os.makedirs(new_path, exist_ok=True)
            except Exception as e:
                QMessageBox.critical(self, "Erreur", f"Impossible de créer le dossier :\n{e}")
                return
            
            # Déplacer les fichiers si demandé
            if move_files and os.path.exists(self.apath):
                try:
                    # Copier tous les fichiers
                    for item in os.listdir(self.apath):
                        src = os.path.join(self.apath, item)
                        dst = os.path.join(new_path, item)
                        
                        if os.path.isfile(src):
                            shutil.copy2(src, dst)
                        elif os.path.isdir(src):
                            shutil.copytree(src, dst, dirs_exist_ok=True)
                    
                    msg = f"✅ Fichiers déplacés avec succès vers :\n{new_path}"
                    QMessageBox.information(self, "Succès", msg)
                    
                except Exception as e:
                    QMessageBox.warning(self, "Avertissement", 
                        f"Erreur lors du déplacement :\n{e}\n\n"
                        f"Le nouveau chemin sera utilisé mais les fichiers n'ont pas été copiés.")
            
            # Mettre à jour le chemin
            self.apath = new_path
            self.config_manager.set_archives_path(new_path)
            self.organizer = ArchiveOrganizer(self.apath)
            self.refresh_tree()
            self.statusBar().showMessage(f"Nouveau chemin : {self.apath}")

    def refresh_tree(self):
        # Sauvegarde de l'état d'expansion
        expanded = []
        for i in range(self.tree.topLevelItemCount()):
            it = self.tree.topLevelItem(i)
            if it.isExpanded(): 
                expanded.append(it.text(0))
            for j in range(it.childCount()):
                c = it.child(j)
                if c.isExpanded(): 
                    expanded.append(f"{it.text(0)}|{c.text(0)}")

        self.tree.clear()
        armoires = self.organizer.data["armoires"]
        arm_its = {}
        non_classes = QTreeWidgetItem(["📂 [À Ranger]"]) if not self.search_active else None

        # Construction de l'arborescence
        for arm, ets in armoires.items():
            a_it = QTreeWidgetItem([arm])
            a_it.setData(0, Qt.UserRole, "ARMOIRE")
            self.tree.addTopLevelItem(a_it)
            if arm in expanded: 
                a_it.setExpanded(True)
            arm_its[arm] = {}
            
            for et in ets:
                e_it = QTreeWidgetItem([et])
                e_it.setData(0, Qt.UserRole, "ETAGERE")
                a_it.addChild(e_it)
                if f"{arm}|{et}" in expanded: 
                    e_it.setExpanded(True)
                arm_its[arm][et] = e_it

        # Ajout des fichiers
        pattern = os.path.join(self.apath, "*.*")
        for fp in glob.glob(pattern):
            if not fp.endswith(('.md', '.txt')) or '.backup' in fp: 
                continue
            if self.search_active and fp not in self.search_results_data: 
                continue
            
            a, e = self.organizer.get_file_location(fp)
            nm = os.path.basename(fp)
            
            if self.search_active: 
                nm = f"({','.join(map(str, self.search_results_data[fp]))}) {nm}"
            
            f_it = QTreeWidgetItem([nm])
            f_it.setData(0, Qt.UserRole, fp)
            
            if a in arm_its and e in arm_its[a]:
                arm_its[a][e].addChild(f_it)
                if self.search_active: 
                    f_it.setFont(0, QFont("", -1, QFont.Bold))
                    arm_its[a][e].setExpanded(True)
                    arm_its[a][e].parent().setExpanded(True)
            elif non_classes: 
                non_classes.addChild(f_it)
        
        if non_classes and non_classes.childCount() > 0: 
            self.tree.addTopLevelItem(non_classes)

    def toggle_expand_all(self):
        any_collapsed = any(not self.tree.topLevelItem(i).isExpanded() 
                           for i in range(self.tree.topLevelItemCount()))
        if any_collapsed:
            self.tree.expandAll()
        else:
            self.tree.collapseAll()

    def on_item_double_clicked(self, it, col):
        d = it.data(0, Qt.UserRole)
        if d == "ARMOIRE":
            n, ok = QInputDialog.getText(self, "Renommer", "Nom Armoire:", text=it.text(0))
            if ok and n and self.organizer.rename_armoire(it.text(0), n): 
                self.refresh_tree()
        elif d == "ETAGERE":
            n, ok = QInputDialog.getText(self, "Renommer", "Nom Étagère:", text=it.text(0))
            if ok and n and self.organizer.rename_etagere(it.parent().text(0), it.text(0), n): 
                self.refresh_tree()

    def show_context_menu(self, pos):
        it = self.tree.itemAt(pos)
        if not it: 
            return
            
        menu = QMenu()
        d = it.data(0, Qt.UserRole)
        
        if d == "ARMOIRE":
            menu.addAction("➕ Étagère").triggered.connect(
                lambda: self.add_et_ui(it.text(0))
            )
        elif d and isinstance(d, str) and os.path.isfile(d):
            m = menu.addMenu("🚚 Ranger")
            arms = self.organizer.data["armoires"]
            for a, ets in arms.items():
                sm = m.addMenu(a)
                for e in ets:
                    sm.addAction(e).triggered.connect(
                        lambda chk, f=d, ar=a, et=e: self.move_f(f, ar, et)
                    )
        
        menu.addSeparator()
        menu.addAction("📁 Nouvelle Armoire").triggered.connect(self.add_arm_ui)
        menu.exec_(self.tree.viewport().mapToGlobal(pos))

    def add_arm_ui(self):
        n, ok = QInputDialog.getText(self, "Armoire", "Nom:")
        if ok and n:
            self.organizer.data["armoires"][n] = ["Général"]
            self.organizer.save()
            self.refresh_tree()

    def add_et_ui(self, a):
        n, ok = QInputDialog.getText(self, "Étagère", "Nom:")
        if ok and n:
            self.organizer.data["armoires"][a].append(n)
            self.organizer.save()
            self.refresh_tree()

    def move_f(self, f, a, e):
        self.organizer.set_file_location(f, a, e)
        self.refresh_tree()

    def open_search(self):
        dlg = QDialog(self)
        dlg.setWindowTitle("Recherche")
        l = QVBoxLayout(dlg)
        
        l.addWidget(QLabel("Mot-clé 1:"))
        w1 = QLineEdit()
        l.addWidget(w1)
        
        l.addWidget(QLabel("Mot-clé 2 (optionnel):"))
        w2 = QLineEdit()
        l.addWidget(w2)
        
        c = QCheckBox("Sensible à la casse")
        l.addWidget(c)
        
        b = QPushButton("Rechercher")
        l.addWidget(b)
        b.clicked.connect(dlg.accept)
        
        if dlg.exec_() == QDialog.Accepted and w1.text():
            kws = [w1.text()]
            if w2.text():
                kws.append(w2.text())
            
            self.search_results_data = {}
            pattern = os.path.join(self.apath, "*.*")
            
            for fp in glob.glob(pattern):
                if not fp.endswith(('.md', '.txt')): 
                    continue
                try:
                    with open(fp, 'r', encoding='utf-8') as f:
                        txt = f.read()
                    
                    fl = 0 if c.isChecked() else re.IGNORECASE
                    cnts = [len(re.findall(re.escape(k), txt, fl)) for k in kws]
                    
                    if all(cnt > 0 for cnt in cnts):
                        self.search_results_data[fp] = tuple(cnts)
                except Exception as e:
                    print(f"Erreur lecture {fp}: {e}")
                    continue
            
            self.search_keywords = kws
            self.search_active = True
            self.act_clear.setVisible(True)
            self.refresh_tree()
            
            msg = f"{len(self.search_results_data)} fichier(s) trouvé(s)"
            self.statusBar().showMessage(msg)

    def clear_search(self):
        self.search_active = False
        self.act_clear.setVisible(False)
        self._occurrence_cursors = []
        self.ed.setExtraSelections([])
        self.refresh_tree()
        self.statusBar().showMessage("Recherche effacée")

    def on_item_clicked(self, it):
        fp = it.data(0, Qt.UserRole)
        if fp and isinstance(fp, str) and os.path.isfile(fp):
            try:
                with open(fp, 'r', encoding='utf-8') as f:
                    self.ed.setPlainText(f.read())
                if self.search_active:
                    self.highlight_content()
            except Exception as e:
                self.ed.setPlainText(f"Erreur de lecture: {e}")

    def highlight_content(self):
        self._occurrence_cursors = []
        extra_selections = []
        doc = self.ed.document()
        colors = ["#FFEB3B", "#00BCD4", "#4CAF50", "#FF9800"]
        
        for i, kw in enumerate(self.search_keywords):
            color = QColor(colors[i % len(colors)])
            cursor = QTextCursor(doc)
            
            while True:
                cursor = doc.find(kw, cursor)
                if cursor.isNull():
                    break
                
                sel = QTextEdit.ExtraSelection()
                sel.cursor = QTextCursor(cursor)
                sel.format.setBackground(color)
                extra_selections.append(sel)
                self._occurrence_cursors.append(QTextCursor(cursor))
        
        self._occurrence_cursors.sort(key=lambda c: c.position())
        self.ed.setExtraSelections(extra_selections)
        self._current_occ_idx = -1

    def keyPressEvent(self, event):
        if self.search_active and event.key() == Qt.Key_F4:
            delta = -1 if event.modifiers() & Qt.ShiftModifier else 1
            self.nav_occ(delta)
        else:
            super().keyPressEvent(event)

    def nav_occ(self, delta):
        if not self._occurrence_cursors:
            return
        
        self._current_occ_idx = (self._current_occ_idx + delta) % len(self._occurrence_cursors)
        self.ed.setTextCursor(self._occurrence_cursors[self._current_occ_idx])
        
        curr = self._current_occ_idx + 1
        total = len(self._occurrence_cursors)
        self.statusBar().showMessage(f"Occurrence {curr}/{total}")

    def quick_backup(self):
        backup_base = os.path.dirname(self.apath)
        d = os.path.join(backup_base, "sauvegardes")
        os.makedirs(d, exist_ok=True)
        
        timestamp = datetime.now().strftime('%Y%m%d_%H%M')
        archive_path = os.path.join(d, f"archive_{timestamp}")
        
        try:
            shutil.make_archive(archive_path, 'zip', self.apath)
            self.statusBar().showMessage(f"Sauvegarde créée: {archive_path}.zip")
        except Exception as e:
            QMessageBox.warning(self, "Erreur", f"Échec de la sauvegarde: {e}")

    def toggle_theme(self):
        self.sombre = not self.sombre
        if self.sombre:
            t = {"fond": "#202124", "txt": "#E8EAED"}
        else:
            t = {"fond": "#FFF", "txt": "#202124"}
        
        stylesheet = f"""
            QMainWindow, QTreeWidget, QTextEdit {{
                background: {t['fond']};
                color: {t['txt']};
            }}
        """
        self.setStyleSheet(stylesheet)

# ----------------------------------------------------- POINT D'ENTRÉE
if __name__ == "__main__":
    # Configuration pour Windows
    if platform.system() == "Windows":
        QApplication.setAttribute(Qt.AA_EnableHighDpiScaling, True)
        QApplication.setAttribute(Qt.AA_UseHighDpiPixmaps, True)
    
    app = QApplication(sys.argv)
    win = WriterApp()
    win.showMaximized()
    sys.exit(app.exec_())
