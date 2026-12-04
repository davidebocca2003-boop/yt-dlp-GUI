#!/usr/bin/python3
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import threading
from collections import deque
from pathlib import Path
from urllib.request import urlopen

import gi

gi.require_version("Gtk", "3.0")
gi.require_version("Gdk", "3.0")
gi.require_version("GdkPixbuf", "2.0")
from gi.repository import Gdk, GdkPixbuf, Gio, GLib, Gtk, Pango


from core import (
    DownloadJob, app_data_dir, failure_message, format_choices,
    is_web_url, load_preferences, load_queue, playlist_rows, queued_links, save_preferences, save_queue, thumbnails,
)


APP_DIR = Path(__file__).resolve().parent
ICON = APP_DIR / "assets" / "scarica-video.png"
VERSION = (APP_DIR / "VERSION").read_text(encoding="ascii").strip().removesuffix(".0")


class DownloaderWindow(Gtk.Window):
    def __init__(self):
        super().__init__(title=f"Scarica video · {VERSION}")
        self.set_default_size(850, 540)
        self.set_icon_from_file(str(ICON))
        self.set_border_width(18)
        self.connect("destroy", self.close)
        local_bin = str(Path.home() / ".local/bin")
        os.environ["PATH"] = os.pathsep.join((str(app_data_dir() / "bin"), local_bin, os.environ.get("PATH", os.defpath)))
        self.binary = shutil.which("yt-dlp")
        self.can_merge = bool(shutil.which("ffmpeg"))
        self.loaded_url = None
        self.process = None
        self.preview_id = 0
        self.preview_timer = 0
        self.cancelled = False
        self.choices = {}
        self.details = ""
        self.queue_active = None
        self.queue_processed = 0
        self.queue_total = 0
        self.queue_failures = 0
        preferences = load_preferences()

        layout = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
        self.add(layout)
        link_bar = Gtk.Box(spacing=8)
        layout.pack_start(link_bar, False, False, 0)
        self.url = Gtk.Entry(placeholder_text="Incolla il link di un video o di una playlist")
        self.url.connect("activate", self.analyze)
        self.url.connect("changed", self.link_changed)
        link_bar.pack_start(self.url, True, True, 0)
        self.paste_button = self.button(link_bar, "Incolla", self.paste_link)
        self.analyze_button = self.button(link_bar, "Analizza", self.analyze)
        self.update_button = self.button(link_bar, "Aggiorna motore", self.update_engine)
        self.update_button.set_tooltip_text("Scarica le versioni ufficiali di yt-dlp e Deno nella cartella dell’app.")

        self.single_video = Gtk.CheckButton(label="Solo il video del link")
        self.single_video.set_tooltip_text("Usa il singolo video anche se il link contiene un riferimento a una playlist.")
        self.single_video.connect("toggled", self.link_changed)
        layout.pack_start(self.single_video, False, False, 0)

        content = Gtk.Paned(orientation=Gtk.Orientation.HORIZONTAL)
        content.set_position(455)
        layout.pack_start(content, True, True, 0)
        left = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
        content.pack1(left, True, False)
        self.rows = Gtk.ListStore(bool, int, str, object)
        self.listing = Gtk.TreeView(model=self.rows)
        toggle = Gtk.CellRendererToggle()
        toggle.connect("toggled", self.toggle_row)
        self.listing.append_column(Gtk.TreeViewColumn("Scarica", toggle, active=0))
        title = Gtk.CellRendererText()
        title.set_property("ellipsize", Pango.EllipsizeMode.END)
        column = Gtk.TreeViewColumn("Video", title, text=2)
        column.set_expand(True)
        self.listing.append_column(column)
        self.listing.get_selection().connect("changed", self.preview_selection)
        scroll = Gtk.ScrolledWindow()
        scroll.set_shadow_type(Gtk.ShadowType.IN)
        scroll.add(self.listing)
        left.pack_start(scroll, True, True, 0)
        selection_bar = Gtk.Box(spacing=6)
        left.pack_start(selection_bar, False, False, 0)
        self.button(selection_bar, "Seleziona tutti", self.select_all, True)
        self.button(selection_bar, "Deseleziona tutti", self.select_all, False)
        self.selection_bar = selection_bar

        preview = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=7)
        preview.set_margin_start(12)
        preview.set_size_request(320, -1)
        content.pack2(preview, False, False)
        self.image = Gtk.Image()
        self.image.set_size_request(320, 185)
        preview.pack_start(self.image, False, False, 0)
        self.caption = Gtk.Label(wrap=True, max_width_chars=42)
        preview.pack_start(self.caption, False, False, 0)
        self.preview_message = Gtk.Label()
        preview.pack_start(self.preview_message, False, False, 0)

        options = Gtk.Box(spacing=8)
        layout.pack_start(options, False, False, 0)
        self.mode = Gtk.ComboBoxText()
        self.mode.append("video", "Video")
        self.mode.append("audio", "Solo audio")
        self.mode.set_active_id(preferences.get("mode", "video"))
        self.mode.connect("changed", self.update_choices)
        options.pack_start(self.mode, False, False, 0)
        options.pack_start(Gtk.Label(label="Qualità / formato"), False, False, 0)
        self.quality = Gtk.ComboBoxText()
        options.pack_start(self.quality, True, True, 0)
        self.cookies = Gtk.ComboBoxText()
        self.cookies.append("none", "Senza cookie")
        for browser in ("Firefox", "Chrome", "Chromium", "Brave"):
            self.cookies.append(browser.lower(), f"Cookie da {browser}")
        self.cookies.set_active_id("none")
        self.cookies.set_tooltip_text("Usa la sessione del browser per questo link. I cookie non vengono esportati in un file.")
        self.cookies.connect("changed", self.link_changed)
        options.pack_end(self.cookies, False, False, 0)

        settings = Gtk.Box(spacing=8)
        layout.pack_start(settings, False, False, 0)
        self.folder = Gtk.FileChooserButton.new("Cartella di destinazione", Gtk.FileChooserAction.SELECT_FOLDER)
        videos = GLib.get_user_special_dir(GLib.UserDirectory.DIRECTORY_VIDEOS)
        default_folder = videos if videos and Path(videos).is_dir() else str(Path.home())
        self.folder.set_filename(preferences.get("folder", default_folder))
        self.folder.connect("file-set", self.remember_preferences)
        self.mode.connect("changed", self.remember_preferences)
        settings.pack_start(self.folder, True, True, 0)
        self.open_folder_button = self.button(settings, "Apri cartella", self.open_folder)
        self.download_button = self.button(settings, "Scarica", self.download)
        self.download_button.get_style_context().add_class("suggested-action")
        self.cancel_button = self.button(settings, "Annulla", self.cancel)
        queue_controls = Gtk.Box(spacing=8)
        layout.pack_start(queue_controls, False, False, 0)
        self.add_queue_button = self.button(queue_controls, "Accoda selezione", self.enqueue_selection)
        self.add_links_button = self.button(queue_controls, "Accoda link…", self.enqueue_links)
        self.run_queue_button = self.button(queue_controls, "Scarica coda", self.start_queue)

        self.queue_panel = Gtk.Expander(label="Coda")
        layout.pack_start(self.queue_panel, False, True, 0)
        queue_body = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=4)
        self.queue_panel.add(queue_body)
        self.queue = Gtk.ListStore(str, str, str, object)
        self.queue_list = Gtk.TreeView(model=self.queue)
        for label, index in (("Link", 0), ("Formato", 1), ("Stato", 2)):
            renderer = Gtk.CellRendererText(ellipsize=Pango.EllipsizeMode.END)
            column = Gtk.TreeViewColumn(label, renderer, text=index)
            column.set_expand(index == 0)
            column.set_resizable(True)
            self.queue_list.append_column(column)
        self.queue_list.set_tooltip_column(2)
        selection = self.queue_list.get_selection()
        selection.set_mode(Gtk.SelectionMode.MULTIPLE)
        selection.connect("changed", lambda *_: self.refresh())
        queue_scroll = Gtk.ScrolledWindow()
        queue_scroll.set_min_content_height(110)
        queue_scroll.add(self.queue_list)
        queue_body.pack_start(queue_scroll, True, True, 0)
        actions = Gtk.Box(spacing=8)
        queue_body.pack_start(actions, False, False, 0)
        self.remove_queue_button = self.button(actions, "Rimuovi selezionati", self.remove_queue_entries)
        self.retry_queue_button = self.button(actions, "Riprova errori", self.retry_queue_errors)
        self.clear_done_button = self.button(actions, "Pulisci completati", self.clear_completed)

        self.progress = Gtk.ProgressBar()
        layout.pack_start(self.progress, False, False, 0)
        self.status = Gtk.Label(xalign=0, wrap=True, selectable=True)
        status_bar = Gtk.Box(spacing=8)
        status_bar.pack_start(self.status, True, True, 0)
        self.details_button = self.button(status_bar, "Dettagli", self.show_details)
        layout.pack_start(status_bar, False, False, 0)
        self.status.set_text(
            "yt-dlp non trovato."
            if not self.binary else "Incolla un link per iniziare."
        )
        for job, failed in load_queue():
            self.queue.append([job.url, job.label, "Errore · Da riprovare" if failed else "In coda", job])
        self.queue_panel.set_expanded(bool(len(self.queue)))
        self.quality.connect("changed", lambda *_: self.refresh())
        self.preview_selection(self.listing.get_selection())
        self.update_choices()

    @staticmethod
    def button(box, label, action, *args):
        button = Gtk.Button(label=label)
        button.connect("clicked", action, *args)
        box.pack_start(button, False, False, 0)
        return button

    def refresh(self):
        busy = self.process is not None
        valid = is_web_url(self.url.get_text().strip())
        self.url.set_sensitive(not busy)
        self.analyze_button.set_sensitive(not busy and valid and bool(self.binary))
        self.update_button.set_sensitive(not busy)
        self.cookies.set_sensitive(not busy)
        self.paste_button.set_sensitive(not busy)
        self.single_video.set_sensitive(not busy)
        self.details_button.set_sensitive(bool(self.details))
        self.cancel_button.set_sensitive(busy and not self.cancelled)
        self.selection_bar.set_sensitive(not busy and len(self.rows) > 1)
        ready = not busy and bool(self.loaded_url) and self.quality.get_active_id() in self.choices
        self.download_button.set_sensitive(ready)
        self.add_queue_button.set_sensitive(ready)
        self.add_links_button.set_sensitive(not busy)
        waiting = sum(row[2] == "In coda" for row in self.queue)
        self.queue_panel.set_label(f"Coda ({waiting} da scaricare)")
        self.run_queue_button.set_sensitive(not busy and bool(self.binary) and waiting > 0)
        self.remove_queue_button.set_sensitive(
            not busy and self.queue_list.get_selection().count_selected_rows() > 0
        )
        self.retry_queue_button.set_sensitive(not busy and any(row[2].startswith("Errore") for row in self.queue))
        self.clear_done_button.set_sensitive(not busy and any(row[2] == "Completato" for row in self.queue))
        self.mode.set_sensitive(not busy)
        self.quality.set_sensitive(not busy and bool(self.choices))
        self.folder.set_sensitive(not busy)

    def paste_link(self, *_):
        clipboard = Gtk.Clipboard.get(Gdk.SELECTION_CLIPBOARD)
        clipboard.request_text(self.set_pasted_link)

    def set_pasted_link(self, _, text, *_args):
        if not text or self.process is not None:
            return
        links, _ = queued_links(text)
        if len(links) > 1:
            self.enqueue_links(initial_text=text)
        else:
            self.url.set_text(links[0] if links else text.strip())
            self.url.grab_focus()

    def remember_preferences(self, *_):
        try:
            save_preferences(self.folder.get_filename(), self.mode.get_active_id())
        except OSError:
            self.status.set_text("Impossibile salvare le preferenze.")

    def open_folder(self, *_):
        folder = self.folder.get_filename()
        if folder:
            try:
                Gio.AppInfo.launch_default_for_uri(Path(folder).as_uri(), None)
            except GLib.Error as error:
                self.status.set_text(str(error))

    def show_details(self, *_):
        dialog = Gtk.Dialog(title="Dettagli dell’operazione", transient_for=self, modal=True)
        dialog.set_default_size(700, 330)
        dialog.add_button("Chiudi", Gtk.ResponseType.CLOSE)
        text = Gtk.TextView(editable=False, monospace=True, wrap_mode=Gtk.WrapMode.WORD_CHAR)
        text.get_buffer().set_text(self.details)
        scroll = Gtk.ScrolledWindow()
        scroll.add(text)
        dialog.get_content_area().pack_start(scroll, True, True, 0)
        dialog.show_all()
        dialog.run()
        dialog.destroy()

    def playlist_option(self):
        return "--no-playlist" if self.single_video.get_active() else "--yes-playlist"

    def link_changed(self, *_):
        self.loaded_url = None
        self.rows.clear()
        self.progress.set_fraction(0)
        self.status.set_text("Premi Analizza per caricare le qualità disponibili." if self.binary else "Premi Aggiorna motore per installare yt-dlp.")
        self.update_choices()

    def toggle_row(self, _, path):
        if self.process is None:
            self.rows[path][0] = not self.rows[path][0]
            self.update_choices()

    def select_all(self, _, selected):
        for row in self.rows:
            row[0] = selected
        self.update_choices()

    def update_choices(self, *_):
        selection = [row[3] for row in self.rows if row[0]]
        mode = self.mode.get_active_id()
        previous = self.quality.get_active_id()
        self.choices = format_choices(selection, mode, self.can_merge)
        self.quality.remove_all()
        for key, (label, _) in self.choices.items():
            self.quality.append(key, label)
        if self.choices:
            self.quality.set_active_id(previous if previous in self.choices else "best")
        else:
            label = "Analizza un link" if not self.loaded_url else "Nessun formato disponibile"
            if self.loaded_url and not selection:
                label = "Seleziona almeno un video"
            elif selection and mode == "audio" and not self.can_merge:
                label = "Per estrarre l’audio serve FFmpeg"
            self.quality.append("unavailable", label)
            self.quality.set_active_id("unavailable")
        self.refresh()

    def preview_selection(self, selection):
        self.preview_id += 1
        if self.preview_timer:
            GLib.source_remove(self.preview_timer)
            self.preview_timer = 0
        self.image.set_from_icon_name("image-x-generic", Gtk.IconSize.DIALOG)
        model, iterator = selection.get_selected()
        if iterator is None:
            self.caption.set_text("")
            self.preview_message.set_text("Seleziona un video per vedere l’anteprima.")
            return
        self.caption.set_text(model[iterator][2])
        self.preview_message.set_text("Caricamento anteprima…")
        self.preview_timer = GLib.timeout_add(
            200, self.start_thumbnail, self.preview_id, thumbnails(model[iterator][3])
        )

    def start_thumbnail(self, preview_id, urls):
        self.preview_timer = 0
        threading.Thread(target=self.fetch_thumbnail, args=(preview_id, urls), daemon=True).start()
        return False

    def fetch_thumbnail(self, preview_id, urls):
        for url in urls[:5]:
            if preview_id != self.preview_id:
                return
            try:
                with urlopen(url, timeout=6) as response:
                    data = response.read(4 * 1024 * 1024 + 1)
                if len(data) > 4 * 1024 * 1024:
                    continue
                loader = GdkPixbuf.PixbufLoader()
                loader.connect("size-prepared", self.scale_thumbnail)
                loader.write(data)
                loader.close()
                pixbuf = loader.get_pixbuf()
                if pixbuf is not None:
                    GLib.idle_add(self.show_thumbnail, preview_id, pixbuf)
                    return
            except (OSError, GLib.Error, ValueError):
                continue
        GLib.idle_add(self.show_thumbnail, preview_id, None)

    @staticmethod
    def scale_thumbnail(loader, width, height):
        scale = min(320 / width, 185 / height, 1)
        loader.set_size(max(1, int(width * scale)), max(1, int(height * scale)))

    def show_thumbnail(self, preview_id, pixbuf):
        if preview_id == self.preview_id:
            if pixbuf is not None:
                self.image.set_from_pixbuf(pixbuf)
            self.preview_message.set_text("" if pixbuf is not None else "Anteprima non disponibile.")

    def analyze(self, *_):
        url = self.url.get_text().strip()
        if self.process or not self.binary or not is_web_url(url):
            return
        self.rows.clear()
        self.loaded_url = None
        self.update_choices()
        self.start(
            [self.playlist_option(), "--no-flat-playlist", "--ignore-errors", "--dump-single-json", "--", url],
            "Lettura dei formati… Per una playlist può richiedere qualche minuto.",
            lambda output, errors: self.show_results(url, output, errors),
        )

    def show_results(self, url, output, errors):
        try:
            info = json.loads(output)
            if not isinstance(info, dict):
                raise ValueError()
        except ValueError:
            self.status.set_text(failure_message(errors, 1) if errors else "Impossibile leggere le informazioni del link.")
            return
        for index, entry in playlist_rows(info):
            self.rows.append([True, index, entry.get("title") or entry.get("id") or "Video senza titolo", entry])
        if not len(self.rows):
            self.status.set_text(failure_message(errors, 1) if errors else "La playlist è vuota.")
            return
        self.loaded_url = url
        self.listing.get_selection().select_path(Gtk.TreePath.new_first())
        message = f"Video analizzati: {len(self.rows)}." if "entries" in info else "Video trovato."
        if any(line.startswith("ERROR:") for line in errors):
            message += " Alcuni elementi non sono stati analizzati."
        self.status.set_text(message)
        self.update_choices()

    def selected_download(self):
        quality = self.quality.get_active_id()
        if self.process or not self.loaded_url or quality not in self.choices:
            return None
        folder = self.folder.get_filename()
        if not folder:
            self.status.set_text("Scegli una cartella di destinazione.")
            return None
        return DownloadJob(
            self.loaded_url, folder, self.mode.get_active_id(), quality,
            self.single_video.get_active(), tuple(row[1] for row in self.rows if row[0] and row[1]),
            self.cookies.get_active_id(),
        )

    def download(self, *_):
        job = self.selected_download()
        if job:
            self.start(job.arguments(self.can_merge), "Download in corso…", None, browser=job.browser)

    def append_queue(self, job):
        if any(row[2] == "In coda" and row[3] == job for row in self.queue):
            return False
        self.queue.append([job.url, job.label, "In coda", job])
        self.queue_panel.set_expanded(True)
        return True

    def remember_queue(self):
        try:
            save_queue(
                (row[3], row[2].startswith("Errore")) for row in self.queue if row[2] != "Completato"
            )
        except OSError:
            self.status.set_text("Impossibile salvare la coda. I link restano disponibili in questa finestra.")

    def enqueue_selection(self, *_):
        job = self.selected_download()
        if job:
            added = self.append_queue(job)
            message = "Selezione aggiunta alla coda." if added else "La selezione è già in coda."
            if added and job.browser != "none":
                message += " Il link con cookie resta in questa finestra."
            self.status.set_text(message)
            if added:
                self.remember_queue()
            self.refresh()

    def enqueue_links(self, *_args, initial_text=""):
        folder = self.folder.get_filename()
        if not folder:
            self.status.set_text("Scegli una cartella di destinazione.")
            return
        dialog = Gtk.Dialog(title="Accoda link", transient_for=self, modal=True)
        dialog.set_default_size(600, 300)
        dialog.add_button("Annulla", Gtk.ResponseType.CANCEL)
        dialog.add_button("Accoda", Gtk.ResponseType.OK)
        area = dialog.get_content_area()
        area.pack_start(Gtk.Label(label="Incolla un link per riga. Verrà usata la migliore qualità disponibile."), False, False, 8)
        text = Gtk.TextView(wrap_mode=Gtk.WrapMode.WORD_CHAR)
        text.get_buffer().set_text(initial_text)
        scroll = Gtk.ScrolledWindow()
        scroll.add(text)
        area.pack_start(scroll, True, True, 4)
        dialog.show_all()
        response = dialog.run()
        buffer = text.get_buffer()
        links, invalid = queued_links(buffer.get_text(buffer.get_start_iter(), buffer.get_end_iter(), False))
        dialog.destroy()
        if response != Gtk.ResponseType.OK:
            return
        mode = self.mode.get_active_id()
        browser = self.cookies.get_active_id()
        added = 0
        for link in links:
            job = DownloadJob(link, folder, mode, "best", self.single_video.get_active(), browser=browser)
            added += self.append_queue(job)
        message = f"Link aggiunti: {added}."
        if added < len(links):
            message += f" Duplicati saltati: {len(links) - added}."
        if invalid:
            message += f" Righe non valide ignorate: {invalid}."
        if added and browser != "none":
            message += " I link con cookie restano in questa finestra."
        self.status.set_text(message)
        if added:
            self.remember_queue()
        self.refresh()

    def remove_queue_entries(self, *_):
        _, paths = self.queue_list.get_selection().get_selected_rows()
        for path in reversed(paths):
            self.queue.remove(self.queue.get_iter(path))
        self.remember_queue()
        self.refresh()

    def clear_completed(self, *_):
        completed = [row.iter for row in self.queue if row[2] == "Completato"]
        for iterator in completed:
            self.queue.remove(iterator)
        self.refresh()

    def retry_queue_errors(self, *_):
        for row in self.queue:
            if row[2].startswith("Errore"):
                row[2] = "In coda"
        self.remember_queue()
        self.start_queue()

    def start_queue(self, *_):
        if self.process or not self.binary:
            return
        self.queue_processed = self.queue_failures = 0
        self.queue_total = sum(row[2] == "In coda" for row in self.queue)
        self.next_queue_job()

    def next_queue_job(self):
        for row in self.queue:
            if row[2] == "In coda":
                job = row[3]
                self.queue_active = row.iter
                row[2] = "In corso"
                if not self.start(job.arguments(self.can_merge), "Download dalla coda…", None, browser=job.browser):
                    row[2] = "In coda"
                    self.queue_active = None
                self.refresh()
                return
        self.progress.set_fraction(1)
        self.progress.set_show_text(False)
        self.status.set_text(
            f"Coda terminata. Completati: {self.queue_processed - self.queue_failures}. Errori: {self.queue_failures}."
        )

    def finish_queue_job(self, returncode, errors):
        row = self.queue[self.queue_active]
        self.queue_active = None
        if self.cancelled:
            row[2] = "In coda"
            self.progress.set_fraction(0)
            self.progress.set_show_text(False)
            self.status.set_text("Coda interrotta. Premi Scarica coda per riprendere.")
            return
        self.queue_processed += 1
        if returncode or errors:
            row[2] = "Errore · " + failure_message(errors, returncode)
            self.queue_failures += 1
        else:
            row[2] = "Completato"
        self.remember_queue()
        self.next_queue_job()

    def update_engine(self, *_):
        self.launch(
            [sys.executable, "-u", str(APP_DIR / "update_engine.py")],
            "Scaricamento degli aggiornamenti…", self.engine_updated,
        )

    def engine_updated(self, output, _):
        self.binary = shutil.which("yt-dlp")
        self.link_changed()
        self.status.set_text(output.strip() or "Motore aggiornato. Premi Analizza per riprovare.")

    def start(self, args, message, result_callback, *, browser=None):
        command = [self.binary, "--ignore-config", "--socket-timeout", "15", "--extractor-retries", "1"]
        if browser is None:
            browser = self.cookies.get_active_id()
        if browser != "none":
            command.extend(["--cookies-from-browser", browser])
        return self.launch(command + args, message, result_callback)

    def launch(self, command, message, result_callback):
        if self.process is not None:
            return False
        try:
            self.process = subprocess.Popen(
                command, stdout=subprocess.PIPE,
                stderr=subprocess.PIPE if result_callback else subprocess.STDOUT,
                text=True, encoding="utf-8", errors="replace", start_new_session=True,
            )
        except OSError as error:
            self.status.set_text(str(error))
            self.refresh()
            return False
        self.cancelled = False
        self.details = ""
        self.progress.set_fraction(0)
        self.progress.set_show_text(self.queue_active is not None)
        if self.queue_active is not None:
            self.progress.set_text(f"Link {self.queue_processed + 1} di {self.queue_total}")
        self.status.set_text(message)
        self.refresh()
        threading.Thread(target=self.run, args=(self.process, result_callback), daemon=True).start()
        return True

    def run(self, process, result_callback):
        output = ""
        errors = deque(maxlen=40)
        log = deque(maxlen=100)
        if result_callback:
            output, stderr = process.communicate()
            for line in stderr.splitlines():
                log.append(line)
                if line.startswith(("ERROR:", "WARNING:")) or len(errors) == 0:
                    errors.append(line)
        else:
            assert process.stdout is not None
            with process.stdout:
                for line in process.stdout:
                    line = line.strip()
                    if line.startswith("PROGRESS "):
                        match = re.search(r"([\d.]+)%", line)
                        if match:
                            GLib.idle_add(self.progress.set_fraction, min(1, float(match[1]) / 100))
                    elif line:
                        log.append(line)
                        if line.startswith("ERROR:"):
                            errors.append(line)
                        else:
                            GLib.idle_add(self.status.set_text, line[:300])
            process.wait()
        GLib.idle_add(self.finished, process.returncode, output, errors, log, result_callback)

    def finished(self, returncode, output, errors, log, result_callback):
        self.process = None
        self.details = "\n".join(log)
        if self.queue_active is not None:
            self.finish_queue_job(returncode, errors)
        elif self.cancelled:
            self.status.set_text("Operazione annullata.")
            self.progress.set_fraction(0)
        elif returncode or errors and not result_callback:
            self.status.set_text(failure_message(errors, returncode))
        elif result_callback:
            result_callback(output, errors)
        else:
            self.progress.set_fraction(1)
            self.status.set_text("Download completato.")
        self.refresh()

    @staticmethod
    def stop_process(process, sig):
        if process and process.poll() is None:
            try:
                os.killpg(process.pid, sig)
            except ProcessLookupError:
                pass

    def cancel(self, *_):
        self.cancelled = True
        process = self.process
        self.stop_process(process, signal.SIGTERM)
        GLib.timeout_add_seconds(2, self.stop_process, process, signal.SIGKILL)
        self.status.set_text("Annullamento…")
        self.refresh()

    def close(self, *_):
        self.stop_process(self.process, signal.SIGKILL)
        if Gtk.main_level():
            Gtk.main_quit()


def activate(application):
    window = application.get_active_window()
    if window is None:
        window = DownloaderWindow()
        application.add_window(window)
        window.show_all()
    window.present()


if __name__ == "__main__":
    application = Gtk.Application(application_id="io.github.scaricavideo.App")
    application.connect("activate", activate)
    raise SystemExit(application.run(sys.argv))
