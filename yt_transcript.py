#!/usr/bin/env python3
"""YT Transcript: a native desktop app (GTK 4 + libadwaita) that fetches
transcripts of YouTube videos from a link."""
import json
import os
import re
import shutil
import sys
import threading
import urllib.parse
import urllib.request

import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Adw, Gdk, Gio, GLib, Gtk  # noqa: E402

APP_ID = "com.bszewa.YtTranscript"
VERSION = "0.5.1"

try:
    from youtube_transcript_api import YouTubeTranscriptApi
    LIBRARY_MISSING = None
except ImportError as e:  # shown inside the window
    YouTubeTranscriptApi = None
    LIBRARY_MISSING = str(e)


# =====================================================================
# Interface translations. To add a language, copy the "en" dictionary,
# translate the values and add the language to UI_LANGUAGES.
# =====================================================================

STRINGS = {
    "en": {
        "app_name": "YT Transcript",
        "paste_placeholder": "Paste a YouTube video link…",
        "paste_tooltip": "Paste from clipboard",
        "language": "Language:",
        "format": "Format:",
        "formats": ["Plain text", "With timestamps", "SRT subtitles"],
        "fetch": "Get transcript",
        "copy_text": "Copy text",
        "save_file": "Save to file",
        "save_title": "Save transcript",
        "filter_label": "Remove [music] etc.",
        "filter_tip": "Removes sound descriptions in square brackets and ♪ symbols",
        "paragraphs_label": "Paragraphs",
        "paragraphs_tip": "New paragraph on speaker change (>>), after a longer pause or about every 120 words",
        "fetching": "Fetching…",
        "copied": "Copied to clipboard",
        "saved": "Saved: {}",
        "save_failed": "Could not save: {}",
        "missing_lib": "The youtube-transcript-api library is missing. Install it: pip install youtube-transcript-api",
        "bad_link": "This doesn't look like a YouTube video link.",
        "video": "Video",
        "lang_info": "language: {}",
        "words": "{} words",
        "auto_generated": "auto-generated",
        "translated_from": "translated from: {}",
        "fallback": "No subtitles in “{}”. Showing: {}",
        "lang_auto": "Automatic ({})",
        "lang_orig": "Original video language",
        "err_no_subs": "This video has no subtitles.",
        "err_TranscriptsDisabled": "Subtitles are disabled for this video.",
        "err_NoTranscriptFound": "No subtitles in the selected language.",
        "err_VideoUnavailable": "The video is unavailable (private, deleted or wrong link).",
        "err_VideoUnplayable": "The video can't be played (e.g. age restriction).",
        "err_AgeRestricted": "The video is age-restricted.",
        "err_RequestBlocked": "YouTube is temporarily blocking requests from your IP address. Try again later.",
        "err_IpBlocked": "YouTube is temporarily blocking requests from your IP address. Try again later.",
        "err_ConnectionError": "No internet connection.",
        "err_generic": "Could not fetch the transcript ({}).",
        "menu_prefs": "Preferences",
        "menu_about": "About YT Transcript",
        "pref_general": "General",
        "pref_ui_group": "Appearance",
        "pref_ui_lang": "App language",
        "pref_ui_auto": "System ({})",
        "pref_tr_group": "Transcript",
        "pref_tr_default": "Default transcript language",
        "pref_translate": "Translate automatically",
        "pref_translate_sub": "If the video has no subtitles in the selected language, ask YouTube to translate them",
        "about_comment": "Fetch transcripts of YouTube videos",
        "history_tooltip": "History",
        "history_empty": "History is empty",
        "history_clear": "Clear history",
        "history_delete": "Remove from history",
        "history_loaded": "Loaded from history",
    },
    "pl": {
        "app_name": "YT Transcript",
        "paste_placeholder": "Wklej link do filmu z YouTube…",
        "paste_tooltip": "Wklej ze schowka",
        "language": "Język:",
        "format": "Format:",
        "formats": ["Sam tekst", "Ze znacznikami czasu", "Napisy SRT"],
        "fetch": "Pobierz transkrypt",
        "copy_text": "Kopiuj tekst",
        "save_file": "Zapisz do pliku",
        "save_title": "Zapisz transkrypt",
        "filter_label": "Usuń [muzyka] itp.",
        "filter_tip": "Usuwa opisy dźwięków w nawiasach kwadratowych i symbole ♪",
        "paragraphs_label": "Akapity",
        "paragraphs_tip": "Nowy akapit przy zmianie mówiącego (>>), po dłuższej pauzie lub po ok. 120 słowach",
        "fetching": "Pobieram…",
        "copied": "Skopiowano do schowka",
        "saved": "Zapisano: {}",
        "save_failed": "Nie udało się zapisać: {}",
        "missing_lib": "Brak biblioteki youtube-transcript-api. Zainstaluj: pip install youtube-transcript-api",
        "bad_link": "To nie wygląda na link do filmu z YouTube.",
        "video": "Film",
        "lang_info": "język: {}",
        "words": "{} słów",
        "auto_generated": "automatyczne",
        "translated_from": "przetłumaczone z: {}",
        "fallback": "Brak napisów w języku „{}”. Pokazuję: {}",
        "lang_auto": "Automatycznie ({})",
        "lang_orig": "Oryginalny język filmu",
        "err_no_subs": "Ten film nie ma żadnych napisów.",
        "err_TranscriptsDisabled": "Napisy są wyłączone dla tego filmu.",
        "err_NoTranscriptFound": "Brak napisów w wybranym języku.",
        "err_VideoUnavailable": "Film jest niedostępny (prywatny, usunięty lub zły link).",
        "err_VideoUnplayable": "Filmu nie da się odtworzyć (np. ograniczenie wiekowe).",
        "err_AgeRestricted": "Film ma ograniczenie wiekowe.",
        "err_RequestBlocked": "YouTube chwilowo blokuje zapytania z Twojego adresu IP. Spróbuj później.",
        "err_IpBlocked": "YouTube chwilowo blokuje zapytania z Twojego adresu IP. Spróbuj później.",
        "err_ConnectionError": "Brak połączenia z internetem.",
        "err_generic": "Nie udało się pobrać transkryptu ({}).",
        "menu_prefs": "Ustawienia",
        "menu_about": "O aplikacji YT Transcript",
        "pref_general": "Ogólne",
        "pref_ui_group": "Wygląd",
        "pref_ui_lang": "Język aplikacji",
        "pref_ui_auto": "Systemowy ({})",
        "pref_tr_group": "Transkrypt",
        "pref_tr_default": "Domyślny język transkryptu",
        "pref_translate": "Tłumacz automatycznie",
        "pref_translate_sub": "Gdy film nie ma napisów w wybranym języku, poproś YouTube o tłumaczenie",
        "about_comment": "Pobieranie transkryptów filmów z YouTube",
        "history_tooltip": "Historia",
        "history_empty": "Historia jest pusta",
        "history_clear": "Wyczyść historię",
        "history_delete": "Usuń z historii",
        "history_loaded": "Wczytano z historii",
    },
}
# (code, the language's own name)
UI_LANGUAGES = [("en", "English"), ("pl", "Polski")]

# Transcript languages: YouTube code, English name, Polish name
TRANSCRIPT_LANGUAGES = [
    ("en", "English", "Angielski"), ("pl", "Polish", "Polski"),
    ("de", "German", "Niemiecki"), ("fr", "French", "Francuski"),
    ("es", "Spanish", "Hiszpański"), ("it", "Italian", "Włoski"),
    ("pt", "Portuguese", "Portugalski"), ("nl", "Dutch", "Niderlandzki"),
    ("uk", "Ukrainian", "Ukraiński"), ("ru", "Russian", "Rosyjski"),
    ("cs", "Czech", "Czeski"), ("sk", "Slovak", "Słowacki"),
    ("lt", "Lithuanian", "Litewski"), ("hu", "Hungarian", "Węgierski"),
    ("ro", "Romanian", "Rumuński"), ("bg", "Bulgarian", "Bułgarski"),
    ("hr", "Croatian", "Chorwacki"), ("sv", "Swedish", "Szwedzki"),
    ("no", "Norwegian", "Norweski"), ("da", "Danish", "Duński"),
    ("fi", "Finnish", "Fiński"), ("el", "Greek", "Grecki"),
    ("tr", "Turkish", "Turecki"), ("ar", "Arabic", "Arabski"),
    ("he", "Hebrew", "Hebrajski"), ("hi", "Hindi", "Hindi"),
    ("id", "Indonesian", "Indonezyjski"), ("vi", "Vietnamese", "Wietnamski"),
    ("th", "Thai", "Tajski"), ("ja", "Japanese", "Japoński"),
    ("ko", "Korean", "Koreański"),
    ("zh-Hans", "Chinese (Simplified)", "Chiński uproszczony"),
    ("zh-Hant", "Chinese (Traditional)", "Chiński tradycyjny"),
]


# =====================================================================
# Settings, storage paths and system language
# =====================================================================

CONFIG_DIR = os.path.join(GLib.get_user_config_dir(), "yt-transcript")
DATA_DIR = os.path.join(GLib.get_user_data_dir(), "yt-transcript")
SETTINGS_FILE = os.path.join(CONFIG_DIR, "settings.json")
HISTORY_FILE = os.path.join(DATA_DIR, "history.json")
DEFAULT_SETTINGS = {"ui_lang": "auto", "tr_lang": "auto", "translate": True,
                    "filter": True, "paragraphs": True, "format": 0}


def migrate_old_data():
    """Moves settings and history from versions 0.4 and older (yt-transkrypt)."""
    old = [(os.path.join(GLib.get_user_config_dir(), "yt-transkrypt", "ustawienia.json"),
            SETTINGS_FILE),
           (os.path.join(GLib.get_user_data_dir(), "yt-transkrypt", "historia.json"),
            HISTORY_FILE)]
    for src, dst in old:
        if os.path.exists(src) and not os.path.exists(dst):
            try:
                os.makedirs(os.path.dirname(dst), exist_ok=True)
                shutil.copy2(src, dst)
            except OSError:
                pass


def load_settings() -> dict:
    settings = dict(DEFAULT_SETTINGS)
    try:
        with open(SETTINGS_FILE, encoding="utf-8") as f:
            settings.update({k: v for k, v in json.load(f).items() if k in DEFAULT_SETTINGS})
    except (OSError, ValueError):
        pass
    return settings


def save_settings(settings: dict):
    try:
        os.makedirs(CONFIG_DIR, exist_ok=True)
        with open(SETTINGS_FILE, "w", encoding="utf-8") as f:
            json.dump(settings, f, ensure_ascii=False, indent=2)
    except OSError:
        pass


def system_language() -> str:
    """System language as a YouTube language code, e.g. 'pl', 'en', 'zh-Hant'."""
    for name in GLib.get_language_names():
        if name in ("C", "POSIX") or name.startswith("C."):
            continue
        base = name.split(".")[0].split("@")[0]
        code, _sep, region = base.partition("_")
        code = code.lower()
        if code == "zh":
            return "zh-Hant" if region.upper() in ("TW", "HK", "MO") else "zh-Hans"
        if code in ("nb", "nn"):
            return "no"
        if code == "iw":
            return "he"
        return code
    return "en"


class UiLanguage:
    """The current interface language."""
    code = "en"

    @classmethod
    def set(cls, choice: str):
        code = system_language() if choice == "auto" else choice
        cls.code = code if code in STRINGS else "en"


def _(key: str):
    return STRINGS[UiLanguage.code].get(key, STRINGS["en"].get(key, key))


def language_name(code: str) -> str:
    for c, en, pl in TRANSCRIPT_LANGUAGES:
        if c == code:
            return pl if UiLanguage.code == "pl" else en
    for c, own_name in UI_LANGUAGES:
        if c == code:
            return own_name
    return code


def transcript_language_options():
    """(code, label) pairs for the transcript language lists."""
    options = [("auto", _("lang_auto").format(language_name(system_language()))),
               ("orig", _("lang_orig"))]
    names = [(c, pl if UiLanguage.code == "pl" else en) for c, en, pl in TRANSCRIPT_LANGUAGES]
    options += sorted(names, key=lambda x: x[1].lower())
    return options


# =====================================================================
# History
# =====================================================================

HISTORY_LIMIT = 100


class History:
    """Recently fetched transcripts, newest first."""

    def __init__(self, path=HISTORY_FILE):
        self.path = path
        self.entries = []
        try:
            with open(path, encoding="utf-8") as f:
                data = json.load(f)
            self.entries = [self._normalize(e) for e in data
                            if isinstance(e, dict) and ("segments" in e or "fragmenty" in e)]
        except (OSError, ValueError):
            pass

    @staticmethod
    def _normalize(entry):
        """Accepts entries saved by versions 0.4 and older (Polish keys)."""
        old_keys = {"tytul": "title", "opis": "language", "data": "date",
                    "fragmenty": "segments"}
        return {old_keys.get(k, k): v for k, v in entry.items()}

    def save(self):
        try:
            os.makedirs(os.path.dirname(self.path), exist_ok=True)
            tmp = self.path + ".tmp"
            with open(tmp, "w", encoding="utf-8") as f:
                json.dump(self.entries, f, ensure_ascii=False)
            os.replace(tmp, self.path)
        except OSError:
            pass

    def add(self, video_id, url, title, language, segments):
        # the same video in the same language moves to the top instead of repeating
        self.entries = [e for e in self.entries
                        if not (e["id"] == video_id and e["language"] == language)]
        self.entries.insert(0, {"id": video_id, "url": url, "title": title,
                                "language": language,
                                "date": GLib.DateTime.new_now_local().format("%Y-%m-%d %H:%M"),
                                "segments": [list(s) for s in segments]})
        del self.entries[HISTORY_LIMIT:]
        self.save()

    def remove(self, index):
        if 0 <= index < len(self.entries):
            del self.entries[index]
            self.save()

    def clear(self):
        self.entries = []
        self.save()


# =====================================================================
# Fetching transcripts (no GUI)
# =====================================================================

class AppError(Exception):
    def __init__(self, key):
        super().__init__(key)
        self.key = key


def extract_video_id(url: str) -> str:
    url = url.strip()
    if re.fullmatch(r"[\w-]{11}", url):
        return url
    parsed = urllib.parse.urlparse(url if "://" in url else "https://" + url)
    host = parsed.netloc.lower().removeprefix("www.").removeprefix("m.")
    candidate = ""
    if host == "youtu.be":
        candidate = parsed.path.lstrip("/").split("/")[0]
    elif host.endswith("youtube.com") or host.endswith("youtube-nocookie.com"):
        if parsed.path == "/watch":
            candidate = urllib.parse.parse_qs(parsed.query).get("v", [""])[0]
        else:  # /shorts/ID, /embed/ID, /live/ID, /v/ID
            parts = [p for p in parsed.path.split("/") if p]
            candidate = parts[1] if len(parts) >= 2 else ""
    if not re.fullmatch(r"[\w-]{11}", candidate):
        raise AppError("bad_link")
    return candidate


def fetch_title(video_id: str) -> str | None:
    try:
        url = ("https://www.youtube.com/oembed?format=json&url="
               + urllib.parse.quote(f"https://www.youtube.com/watch?v={video_id}"))
        with urllib.request.urlopen(url, timeout=10) as r:
            return json.load(r).get("title")
    except Exception:
        return None


def _matches(track_code: str, wanted: str) -> bool:
    """'en' matches 'en', 'en-US', 'en-GB'; 'zh-Hans' matches only itself and 'zh-CN'."""
    a, b = track_code.lower(), wanted.lower()
    if a == b:
        return True
    if b == "zh-hans":
        return a in ("zh", "zh-cn", "zh-sg")
    if b == "zh-hant":
        return a in ("zh-tw", "zh-hk")
    return a.split("-")[0] == b and not b.startswith("zh")


def _describe(track, translated_from=None) -> str:
    text = track.language
    if translated_from:
        return f"{text} ({_('translated_from').format(translated_from)})"
    if track.is_generated and "(" not in text:  # YouTube usually adds "(auto-generated)"
        text += f" ({_('auto_generated')})"
    return text


def fetch_transcript(video_id: str, target: str, translate: bool):
    """target: a language code, 'auto' (system language) or 'orig' (video language).
    Returns (segments, language_description, warning_or_None)."""
    api = YouTubeTranscriptApi()
    tracks = sorted(api.list(video_id), key=lambda t: t.is_generated)  # manual first
    if not tracks:
        raise AppError("err_no_subs")

    def result(track, translated_from=None, warning=None):
        data = track.fetch()
        return ([(s.start, s.duration, s.text) for s in data],
                _describe(track, translated_from), warning)

    # Auto-generated subtitles are in the language spoken in the video
    original = next((t for t in tracks if t.is_generated), tracks[0])
    if target == "orig":
        return result(original)

    code = system_language() if target == "auto" else target

    # 1. Subtitles in the requested language
    for track in tracks:
        if _matches(track.language_code, code):
            return result(track)

    # 2. YouTube translation (manual subtitles first, they are more accurate)
    if translate:
        for track in tracks:
            if not track.is_translatable:
                continue
            codes = [tl.language_code for tl in track.translation_languages]
            match = next((c for c in codes if _matches(c, code)), None)
            if match:
                try:
                    return result(track.translate(match), translated_from=track.language)
                except Exception:
                    break  # translation failed, fall back below

    # 3. Fallback: English, then the original video language
    fallback = next((t for t in tracks if _matches(t.language_code, "en")), original)
    return result(fallback, warning=_("fallback").format(language_name(code), fallback.language))


def describe_error(e: Exception) -> str:
    if isinstance(e, AppError):
        return _(e.key)
    key = f"err_{type(e).__name__}"
    if key in STRINGS["en"]:
        return _(key)
    return _("err_generic").format(type(e).__name__)


# =====================================================================
# Formatting
# =====================================================================

def format_time(seconds: float, srt: bool = False) -> str:
    ms = int(round(seconds * 1000))
    h, ms = divmod(ms, 3_600_000)
    m, ms = divmod(ms, 60_000)
    s, ms = divmod(ms, 1000)
    if srt:
        return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m:02d}:{s:02d}"


SPEAKER_MARK = re.compile(r"\s*(?:>>|&gt;&gt;)\s*")
SENTENCE_END = re.compile(r"[.!?…。！？][\"'”)]*$")
SOFT_PARAGRAPH = 120   # words: new paragraph at the end of a sentence
HARD_PARAGRAPH = 220   # words: new paragraph even mid-sentence
PAUSE = 2.0            # seconds of silence that start a new paragraph


def clean(text: str, remove_sounds: bool) -> str:
    """Removes sound descriptions like [Music], [Laughter], ♪ and extra spaces."""
    text = text.replace("\n", " ")
    if remove_sounds:
        text = re.sub(r"\[[^\]]*\]", " ", text)
        text = re.sub(r"[♪♫♬]+", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def _text_with_paragraphs(segments, remove_sounds: bool, paragraphs: bool) -> str:
    done, current, words = [], [], 0
    previous_end = None

    def close():
        nonlocal current, words
        if current:
            done.append(" ".join(current))
        current, words = [], 0

    for start, duration, text in segments:
        t = clean(text, remove_sounds)
        if not t:
            continue
        if (paragraphs and previous_end is not None
                and start - previous_end > PAUSE and words >= 40):
            close()
        previous_end = start + duration
        for i, part in enumerate(SPEAKER_MARK.split(t)):
            if i > 0 and paragraphs:
                close()  # >> marks a speaker change
            if part:
                current.append(part)
                words += len(part.split())
        if paragraphs and (words >= HARD_PARAGRAPH
                           or (words >= SOFT_PARAGRAPH and SENTENCE_END.search(t))):
            close()
    close()
    return ("\n\n" if paragraphs else " ").join(done)


def format_transcript(segments, mode: int, remove_sounds: bool = True,
                      paragraphs: bool = True) -> str:
    """mode: 0 plain text, 1 with timestamps, 2 SRT."""
    if mode == 1:
        lines = []
        for start, _duration, text in segments:
            t = clean(text, remove_sounds)
            new_speaker = bool(SPEAKER_MARK.match(t)) if t else False
            t = SPEAKER_MARK.sub(" ", t).strip()
            if not t:
                continue
            if paragraphs and new_speaker and lines:
                lines.append("")
            lines.append(f"[{format_time(start)}] {t}")
        return "\n".join(lines)
    if mode == 2:
        blocks, number = [], 0
        for start, duration, text in segments:
            t = text if not remove_sounds else "\n".join(
                filter(None, (clean(line, True) for line in text.split("\n"))))
            if not t:
                continue  # skip cues that were only [Music]
            number += 1
            blocks.append(f"{number}\n{format_time(start, True)} --> "
                          f"{format_time(start + duration, True)}\n{t}\n")
        return "\n".join(blocks)
    return _text_with_paragraphs(segments, remove_sounds, paragraphs)


def safe_filename(title: str) -> str:
    name = re.sub(r"[^\w .-]", "", title, flags=re.UNICODE).strip()
    return re.sub(r"\s+", " ", name)[:80] or "transcript"


# =====================================================================
# User interface
# =====================================================================

def string_dropdown(labels, searchable=False):
    dropdown = Gtk.DropDown(model=Gtk.StringList.new(labels))
    if searchable:
        dropdown.set_expression(Gtk.PropertyExpression.new(Gtk.StringObject, None, "string"))
        dropdown.set_enable_search(True)
    return dropdown


class MainWindow(Adw.ApplicationWindow):
    def __init__(self, app, state=None):
        super().__init__(application=app, title=_("app_name"))
        self.app = app
        settings = app.settings
        self.set_default_size(860, 660)
        self.segments = None
        self.title_text = None
        self.language_info = None
        self.last_video_id = None

        self.toasts = Adw.ToastOverlay()
        view = Adw.ToolbarView()
        header = Adw.HeaderBar()

        # main menu
        menu = Gio.Menu()
        menu.append(_("menu_prefs"), "app.preferences")
        menu.append(_("menu_about"), "app.about")
        header.pack_end(Gtk.MenuButton(icon_name="open-menu-symbolic", menu_model=menu,
                                       primary=True))

        # history
        self.history_list = Gtk.ListBox(selection_mode=Gtk.SelectionMode.NONE)
        self.history_list.add_css_class("boxed-list")
        self.history_list.connect("row-activated", self.load_from_history)
        self.history_scroller = Gtk.ScrolledWindow(child=self.history_list,
                                                   hscrollbar_policy=Gtk.PolicyType.NEVER,
                                                   propagate_natural_height=True,
                                                   max_content_height=420,
                                                   min_content_width=400)
        self.history_empty = Gtk.Label(label=_("history_empty"), margin_top=24,
                                       margin_bottom=24)
        self.history_empty.add_css_class("dim-label")
        self.clear_button = Gtk.Button(label=_("history_clear"), halign=Gtk.Align.CENTER)
        self.clear_button.add_css_class("destructive-action")
        self.clear_button.connect("clicked", self.clear_history)
        history_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10,
                              margin_top=6, margin_bottom=6, margin_start=6, margin_end=6)
        history_box.append(self.history_scroller)
        history_box.append(self.history_empty)
        history_box.append(self.clear_button)
        history_box.set_size_request(420, -1)
        self.history_popover = Gtk.Popover(child=history_box)
        header.pack_start(Gtk.MenuButton(icon_name="document-open-recent-symbolic",
                                         tooltip_text=_("history_tooltip"),
                                         popover=self.history_popover))
        view.add_top_bar(header)

        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12,
                      margin_top=12, margin_bottom=12, margin_start=12, margin_end=12)

        # link entry
        self.entry = Gtk.Entry(placeholder_text=_("paste_placeholder"), hexpand=True)
        self.entry.set_icon_from_icon_name(Gtk.EntryIconPosition.SECONDARY,
                                           "edit-paste-symbolic")
        self.entry.set_icon_tooltip_text(Gtk.EntryIconPosition.SECONDARY, _("paste_tooltip"))
        self.entry.connect("icon-press", self.paste)
        self.entry.connect("activate", self.fetch)
        self.entry.connect("changed", self.on_entry_changed)
        box.append(self.entry)

        # row 1: language, format, fetch button
        row1 = Gtk.Box(spacing=8)
        row1.append(Gtk.Label(label=_("language")))
        self.languages = transcript_language_options()
        self.language_dropdown = string_dropdown([label for _c, label in self.languages],
                                                 searchable=True)
        self.language_dropdown.set_selected(self._language_index(settings["tr_lang"]))
        row1.append(self.language_dropdown)
        row1.append(Gtk.Label(label=_("format"), margin_start=8))
        self.format_dropdown = string_dropdown(_("formats"))
        self.format_dropdown.set_selected(settings["format"] if 0 <= settings["format"] <= 2 else 0)
        self.format_dropdown.connect("notify::selected", self.refresh_text)
        row1.append(self.format_dropdown)
        row1.append(Gtk.Box(hexpand=True))
        self.spinner = Gtk.Spinner()
        row1.append(self.spinner)
        self.fetch_button = Gtk.Button(label=_("fetch"))
        self.fetch_button.add_css_class("suggested-action")
        self.fetch_button.connect("clicked", self.fetch)
        row1.append(self.fetch_button)
        box.append(row1)

        # row 2: filtering and paragraphs
        row2 = Gtk.Box(spacing=12)
        self.filter_check = Gtk.CheckButton(label=_("filter_label"), active=settings["filter"],
                                            tooltip_text=_("filter_tip"))
        self.filter_check.connect("toggled", self.refresh_text)
        row2.append(self.filter_check)
        self.paragraphs_check = Gtk.CheckButton(label=_("paragraphs_label"),
                                                active=settings["paragraphs"],
                                                tooltip_text=_("paragraphs_tip"))
        self.paragraphs_check.connect("toggled", self.refresh_text)
        row2.append(self.paragraphs_check)
        box.append(row2)

        self.info = Gtk.Label(xalign=0, wrap=True)
        self.info.add_css_class("dim-label")
        box.append(self.info)

        # transcript text
        self.buffer = Gtk.TextBuffer()
        text_view = Gtk.TextView(buffer=self.buffer, wrap_mode=Gtk.WrapMode.WORD_CHAR,
                                 top_margin=10, bottom_margin=10,
                                 left_margin=10, right_margin=10)
        self.toasts.set_child(Gtk.Frame(child=Gtk.ScrolledWindow(vexpand=True, child=text_view)))
        box.append(self.toasts)

        # bottom buttons
        buttons = Gtk.Box(spacing=12, halign=Gtk.Align.CENTER)
        self.copy_button = Gtk.Button(label=_("copy_text"))
        self.copy_button.add_css_class("pill")
        self.copy_button.add_css_class("suggested-action")
        self.copy_button.connect("clicked", self.copy)
        self.save_button = Gtk.Button(label=_("save_file"))
        self.save_button.add_css_class("pill")
        self.save_button.connect("clicked", self.save)
        buttons.append(self.copy_button)
        buttons.append(self.save_button)
        box.append(buttons)

        view.set_content(box)
        self.set_content(view)
        self.set_actions_enabled(False)
        self.refresh_history()

        if LIBRARY_MISSING:
            self.info.set_text(_("missing_lib"))
            self.fetch_button.set_sensitive(False)

        if state:  # restored after the interface language changes
            self.last_video_id = state.get("last_video_id")
            self.entry.set_text(state.get("url", ""))
            self.segments = state.get("segments")
            self.title_text = state.get("title")
            self.language_info = state.get("language_info")
            if self.segments is not None:
                self.show_info()
                self.refresh_text()

    # --- helpers ---
    def _language_index(self, code):
        for i, (c, _label) in enumerate(self.languages):
            if c == code:
                return i
        return 0

    def get_state(self) -> dict:
        return {"url": self.entry.get_text(), "segments": self.segments,
                "title": self.title_text, "language_info": self.language_info,
                "last_video_id": self.last_video_id}

    def toast(self, text):
        self.toasts.add_toast(Adw.Toast(title=text, timeout=3))

    def set_actions_enabled(self, enabled: bool):
        for button in (self.copy_button, self.save_button):
            button.set_sensitive(enabled)

    def current_text(self) -> str:
        start, end = self.buffer.get_bounds()
        return self.buffer.get_text(start, end, False)

    def remember_options(self):
        settings = self.app.settings
        settings["filter"] = self.filter_check.get_active()
        settings["paragraphs"] = self.paragraphs_check.get_active()
        settings["format"] = self.format_dropdown.get_selected()
        save_settings(settings)

    def set_default_language(self, code):
        self.language_dropdown.set_selected(self._language_index(code))

    def show_info(self):
        words = len(format_transcript(self.segments, 0).split())
        self.info.set_text("  •  ".join([self.title_text or _("video"),
                                          _("lang_info").format(self.language_info),
                                          _("words").format(words)]))

    # --- fetching ---
    def paste(self, *_args):
        self.get_clipboard().read_text_async(None, self._on_pasted)

    def _on_pasted(self, clipboard, result):
        try:
            text = clipboard.read_text_finish(result)
        except GLib.Error:
            text = None
        if text:
            self.entry.set_text(text.strip())  # "changed" starts the download

    def on_entry_changed(self, *_args):
        try:
            video_id = extract_video_id(self.entry.get_text())
        except AppError:
            return
        if video_id != self.last_video_id and self.fetch_button.get_sensitive():
            self.fetch()

    def fetch(self, *_args):
        try:
            video_id = extract_video_id(self.entry.get_text())
        except AppError as e:
            self.toast(describe_error(e))
            return
        self.last_video_id = video_id
        target = self.languages[self.language_dropdown.get_selected()][0]
        translate = self.app.settings["translate"]
        self.fetch_button.set_sensitive(False)
        self.spinner.start()
        self.info.set_text(_("fetching"))
        threading.Thread(target=self._fetch_worker, args=(video_id, target, translate),
                         daemon=True).start()

    def _fetch_worker(self, video_id, target, translate):
        try:
            segments, language, warning = fetch_transcript(video_id, target, translate)
            title = fetch_title(video_id)
            GLib.idle_add(self._on_fetched, segments, language, warning, title, None)
        except Exception as e:
            GLib.idle_add(self._on_fetched, None, None, None, None, describe_error(e))

    def _on_fetched(self, segments, language, warning, title, error):
        self.spinner.stop()
        self.fetch_button.set_sensitive(True)
        if error:
            self.info.set_text(error)
            self.toast(error)
            return False
        self.segments, self.title_text, self.language_info = segments, title, language
        self.app.history.add(self.last_video_id, self.entry.get_text().strip(),
                             title, language, segments)
        self.app.refresh_history_everywhere()
        self.show_info()
        self.refresh_text()
        if warning:
            self.toast(warning)
        return False

    def refresh_text(self, *_args):
        if not hasattr(self, "paragraphs_check"):
            return  # still building the window
        self.remember_options()
        if self.segments is None:
            return
        self.buffer.set_text(format_transcript(self.segments,
                                               self.format_dropdown.get_selected(),
                                               self.filter_check.get_active(),
                                               self.paragraphs_check.get_active()))
        self.set_actions_enabled(True)

    # --- history ---
    def refresh_history(self):
        while (row := self.history_list.get_first_child()) is not None:
            self.history_list.remove(row)
        entries = self.app.history.entries
        for i, entry in enumerate(entries):
            row = Adw.ActionRow(
                title=GLib.markup_escape_text(entry.get("title") or entry["id"]),
                subtitle=GLib.markup_escape_text(
                    f"{entry.get('date', '')}  •  {entry.get('language', '')}"),
                activatable=True, title_lines=2)
            delete = Gtk.Button(icon_name="user-trash-symbolic", valign=Gtk.Align.CENTER,
                                tooltip_text=_("history_delete"))
            delete.add_css_class("flat")
            delete.connect("clicked", self.remove_from_history, i)
            row.add_suffix(delete)
            row.index = i
            self.history_list.append(row)
        empty = not entries
        self.history_scroller.set_visible(not empty)
        self.history_empty.set_visible(empty)
        self.clear_button.set_visible(not empty)

    def load_from_history(self, _list, row):
        entry = self.app.history.entries[row.index]
        self.history_popover.popdown()
        self.last_video_id = entry["id"]  # so setting the link doesn't trigger a download
        self.entry.set_text(entry.get("url") or entry["id"])
        self.segments = [tuple(s) for s in entry["segments"]]
        self.title_text, self.language_info = entry.get("title"), entry.get("language")
        self.show_info()
        self.refresh_text()
        self.toast(_("history_loaded"))

    def remove_from_history(self, _button, index):
        self.app.history.remove(index)
        self.app.refresh_history_everywhere()

    def clear_history(self, *_args):
        self.app.history.clear()
        self.app.refresh_history_everywhere()

    # --- copy and save ---
    def copy(self, *_args):
        self.get_clipboard().set(self.current_text())
        self.toast(_("copied"))

    def save(self, *_args):
        dialog = Gtk.FileDialog(title=_("save_title"))
        extension = ".srt" if self.format_dropdown.get_selected() == 2 else ".txt"
        dialog.set_initial_name(safe_filename(self.title_text or "transcript") + extension)
        dialog.save(self, None, self._on_save_chosen)

    def _on_save_chosen(self, dialog, result):
        try:
            file = dialog.save_finish(result)
        except GLib.Error:
            return  # cancelled
        try:
            with open(file.get_path(), "w", encoding="utf-8") as f:
                f.write(self.current_text() + "\n")
            self.toast(_("saved").format(file.get_basename()))
        except OSError as e:
            self.toast(_("save_failed").format(e.strerror))


def show_preferences(app, parent):
    settings = app.settings
    page = Adw.PreferencesPage(title=_("pref_general"), icon_name="preferences-system-symbolic")

    # app language
    ui_group = Adw.PreferencesGroup(title=_("pref_ui_group"))
    ui_options = [("auto", _("pref_ui_auto").format(language_name(system_language())))] \
        + UI_LANGUAGES
    ui_row = Adw.ComboRow(title=_("pref_ui_lang"),
                          model=Gtk.StringList.new([label for _c, label in ui_options]))
    ui_row.set_selected(next((i for i, (c, _label) in enumerate(ui_options)
                              if c == settings["ui_lang"]), 0))

    def on_ui_language(row, _param):
        code = ui_options[row.get_selected()][0]
        if code != settings["ui_lang"]:
            settings["ui_lang"] = code
            save_settings(settings)
            GLib.idle_add(app.rebuild_interface)
    ui_row.connect("notify::selected", on_ui_language)
    ui_group.add(ui_row)
    page.add(ui_group)

    # transcript language
    tr_group = Adw.PreferencesGroup(title=_("pref_tr_group"))
    tr_options = transcript_language_options()
    tr_row = Adw.ComboRow(title=_("pref_tr_default"),
                          model=Gtk.StringList.new([label for _c, label in tr_options]))
    tr_row.set_selected(next((i for i, (c, _label) in enumerate(tr_options)
                              if c == settings["tr_lang"]), 0))

    def on_transcript_language(row, _param):
        settings["tr_lang"] = tr_options[row.get_selected()][0]
        save_settings(settings)
        window = app.main_window()
        if window is not None:
            window.set_default_language(settings["tr_lang"])
    tr_row.connect("notify::selected", on_transcript_language)
    tr_group.add(tr_row)

    translate_row = Adw.SwitchRow(title=_("pref_translate"), subtitle=_("pref_translate_sub"),
                                  active=settings["translate"])

    def on_translate(row, _param):
        settings["translate"] = row.get_active()
        save_settings(settings)
    translate_row.connect("notify::active", on_translate)
    tr_group.add(translate_row)
    page.add(tr_group)

    if hasattr(Adw, "PreferencesDialog"):  # libadwaita 1.5+
        dialog = Adw.PreferencesDialog(title=_("menu_prefs"))
        dialog.add(page)
        dialog.present(parent)
    else:
        dialog = Adw.PreferencesWindow(title=_("menu_prefs"), transient_for=parent, modal=True)
        dialog.add(page)
        dialog.present()


class Application(Adw.Application):
    def __init__(self):
        super().__init__(application_id=APP_ID,
                         flags=Gio.ApplicationFlags.DEFAULT_FLAGS)
        migrate_old_data()
        self.settings = load_settings()
        self.history = History()
        UiLanguage.set(self.settings["ui_lang"])

    def do_startup(self):
        Adw.Application.do_startup(self)
        # icon next to the program (Windows, or running from the repository)
        here = os.path.dirname(os.path.abspath(__file__))
        theme = Gtk.IconTheme.get_for_display(Gdk.Display.get_default())
        for path in (os.path.join(here, "icons"), os.path.join(here, "data")):
            if os.path.isdir(path):
                theme.add_search_path(path)
        for name, callback, shortcuts in (
                ("preferences", self.show_preferences, ["<Control>comma"]),
                ("about", self.show_about, []),
                ("quit", lambda *_args: self.quit(), ["<Control>q"])):
            action = Gio.SimpleAction.new(name, None)
            action.connect("activate", callback)
            self.add_action(action)
            if shortcuts:
                self.set_accels_for_action(f"app.{name}", shortcuts)

    def main_window(self):
        return next((w for w in self.get_windows() if isinstance(w, MainWindow)), None)

    def do_activate(self):
        window = self.main_window() or MainWindow(self)
        window.present()

    def refresh_history_everywhere(self):
        for w in self.get_windows():
            if isinstance(w, MainWindow):
                w.refresh_history()

    def show_preferences(self, *_args):
        show_preferences(self, self.main_window())

    def show_about(self, *_args):
        params = dict(application_name=_("app_name"), application_icon=APP_ID,
                      version=VERSION, developer_name="bszewa",
                      comments=_("about_comment"), license_type=Gtk.License.MIT_X11)
        if hasattr(Adw, "AboutDialog"):  # libadwaita 1.5+
            Adw.AboutDialog(**params).present(self.main_window())
        else:
            Adw.AboutWindow(transient_for=self.main_window(), **params).present()

    def rebuild_interface(self):
        """After a language change: a new window in the new language, same content."""
        UiLanguage.set(self.settings["ui_lang"])
        for w in self.get_windows():  # preferences window on older libadwaita
            if not isinstance(w, MainWindow):
                w.destroy()
        old = self.main_window()
        state = old.get_state() if old is not None else None
        MainWindow(self, state).present()
        if old is not None:
            old.destroy()
        GLib.idle_add(self.show_preferences)  # reopen preferences in the new language
        return False


if __name__ == "__main__":
    sys.exit(Application().run(sys.argv))
