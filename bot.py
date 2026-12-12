import os
import re
import zipfile
import tempfile
import urllib.parse
from collections import deque

import requests
from bs4 import BeautifulSoup
import telebot
from telebot import types

# ==========================================
# Bot Core Configuration
# ==========================================
BOT_TOKEN = os.getenv("BOT_TOKEN", "9126123690:AAGLsaVHdhnDr2gGrvP1Prd_Y9JqCpWhQL8")
REQUIRED_CHANNEL = "@dev_y7_krd"
LOGAN_GROUP_LINK = "https://t.me/group_scanner_logan"
LOGAN_GROUP_CHAT_ID = os.getenv("LOGAN_GROUP_CHAT_ID", "")  # Optional numeric chat ID (e.g. -1001234567890)
OUTPUT_ZIP_NAME = "y7-and-arise-bot.zip"
MAX_SITE_FILES = 150
MAX_SITE_PAGES = 25
MAX_DOWNLOAD_BYTES = 250 * 1024 * 1024

# Owner & Admins
OWNER_HANDLES = {"y7_krd"}
ADMIN_HANDLES = {"sqlce", "havalsindoryy"}
OWNER_IDS = set()
ADMIN_IDS = set()

OWNER_CONTACT_URL = "https://t.me/y7_krd"
ADMIN_SQLCE_URL = "https://t.me/sqlce"
ADMIN_HAVAL_URL = "https://t.me/havalsindoryy"

bot = telebot.TeleBot(BOT_TOKEN, parse_mode="HTML")

# User state maps:
# user_lang[uid] = "badini" | "sorani" | "ar" | "en"
# user_modes[uid] = "url_to_zip" | "site_to_zip"
# pending_contact[uid] = "owner" | "admin"
user_lang = {}
user_modes = {}
pending_contact = {}
known_users = {}

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/125.0.0.0 Safari/537.36"
    )
}

LANG_LABELS = {
    "badini": "kurdi badini",
    "sorani": "kurdi sorani",
    "ar": "arabic",
    "en": "english",
}

MESSAGES = {
    "badini": {
        "ask_lang": (
            "kurdi badini\n"
            "kurdi sorani\n"
            "arabic\n"
            "english"
        ),
        "btn_lang_badini": "kurdi badini",
        "btn_lang_sorani": "kurdi sorani",
        "btn_lang_ar": "arabic",
        "btn_lang_en": "english",
        "btn_change_lang": "language",
        "join_btn": "join {channel}",
        "check_btn": "verify",
        "not_joined_msg": "{channel}",
        "not_joined_alert": "{channel}",
        "welcome": (
            "{name}\n"
            "{zip_name}\n"
            "URL to ZIP\n"
            "Website to ZIP ({max_files})\n"
            "Owner: @y7_krd | Admins: @sqlce, @havalsindoryy"
        ),
        "btn_url": "URL to ZIP",
        "btn_site": "Website to ZIP",
        "btn_contact": "Owner & Admin",
        "btn_help": "help",
        "contact_menu": (
            "Owner: @y7_krd\n"
            "Admins: @sqlce, @havalsindoryy\n"
            "{group_link}"
        ),
        "btn_dm_owner": "Owner @y7_krd",
        "btn_dm_admin_1": "Admin @sqlce",
        "btn_dm_admin_2": "Admin @havalsindoryy",
        "btn_msg_owner": "send Owner",
        "btn_msg_admin": "send Admin",
        "btn_back_main": "menu",
        "prompt_msg_owner": "Owner (@y7_krd)",
        "prompt_msg_admin": "Admin (@sqlce / @havalsindoryy)",
        "msg_forwarded": "{target} | {group_link}",
        "msg_forward_fail": "{link} | {group_link}",
        "help_text": (
            "{channel}\n"
            "{zip_name}\n"
            "{max_files}\n"
            "Owner: @y7_krd\n"
            "Admins: @sqlce, @havalsindoryy"
        ),
        "mode_url_msg": "URL to ZIP -> {zip_name}",
        "mode_site_msg": "Website to ZIP ({max_files}) -> {zip_name}",
        "invalid_url": "http:// / https://",
        "working": "{zip_name}",
        "done_url": "{zip_name}",
        "done_site": "{zip_name} ({count}/{max_files})",
        "too_large": "50MB",
        "size_limit_err": "250MB",
        "err_prefix": "{err}",
    },
    "sorani": {
        "ask_lang": (
            "kurdi badini\n"
            "kurdi sorani\n"
            "arabic\n"
            "english"
        ),
        "btn_lang_badini": "kurdi badini",
        "btn_lang_sorani": "kurdi sorani",
        "btn_lang_ar": "arabic",
        "btn_lang_en": "english",
        "btn_change_lang": "language",
        "join_btn": "join {channel}",
        "check_btn": "verify",
        "not_joined_msg": "{channel}",
        "not_joined_alert": "{channel}",
        "welcome": (
            "{name}\n"
            "{zip_name}\n"
            "URL to ZIP\n"
            "Website to ZIP ({max_files})\n"
            "Owner: @y7_krd | Admins: @sqlce, @havalsindoryy"
        ),
        "btn_url": "URL to ZIP",
        "btn_site": "Website to ZIP",
        "btn_contact": "Owner & Admin",
        "btn_help": "help",
        "contact_menu": (
            "Owner: @y7_krd\n"
            "Admins: @sqlce, @havalsindoryy\n"
            "{group_link}"
        ),
        "btn_dm_owner": "Owner @y7_krd",
        "btn_dm_admin_1": "Admin @sqlce",
        "btn_dm_admin_2": "Admin @havalsindoryy",
        "btn_msg_owner": "send Owner",
        "btn_msg_admin": "send Admin",
        "btn_back_main": "menu",
        "prompt_msg_owner": "Owner (@y7_krd)",
        "prompt_msg_admin": "Admin (@sqlce / @havalsindoryy)",
        "msg_forwarded": "{target} | {group_link}",
        "msg_forward_fail": "{link} | {group_link}",
        "help_text": (
            "{channel}\n"
            "{zip_name}\n"
            "{max_files}\n"
            "Owner: @y7_krd\n"
            "Admins: @sqlce, @havalsindoryy"
        ),
        "mode_url_msg": "URL to ZIP -> {zip_name}",
        "mode_site_msg": "Website to ZIP ({max_files}) -> {zip_name}",
        "invalid_url": "http:// / https://",
        "working": "{zip_name}",
        "done_url": "{zip_name}",
        "done_site": "{zip_name} ({count}/{max_files})",
        "too_large": "50MB",
        "size_limit_err": "250MB",
        "err_prefix": "{err}",
    },
    "ar": {
        "ask_lang": (
            "kurdi badini\n"
            "kurdi sorani\n"
            "arabic\n"
            "english"
        ),
        "btn_lang_badini": "kurdi badini",
        "btn_lang_sorani": "kurdi sorani",
        "btn_lang_ar": "arabic",
        "btn_lang_en": "english",
        "btn_change_lang": "language",
        "join_btn": "join {channel}",
        "check_btn": "verify",
        "not_joined_msg": "{channel}",
        "not_joined_alert": "{channel}",
        "welcome": (
            "{name}\n"
            "{zip_name}\n"
            "URL to ZIP\n"
            "Website to ZIP ({max_files})\n"
            "Owner: @y7_krd | Admins: @sqlce, @havalsindoryy"
        ),
        "btn_url": "URL to ZIP",
        "btn_site": "Website to ZIP",
        "btn_contact": "Owner & Admin",
        "btn_help": "help",
        "contact_menu": (
            "Owner: @y7_krd\n"
            "Admins: @sqlce, @havalsindoryy\n"
            "{group_link}"
        ),
        "btn_dm_owner": "Owner @y7_krd",
        "btn_dm_admin_1": "Admin @sqlce",
        "btn_dm_admin_2": "Admin @havalsindoryy",
        "btn_msg_owner": "send Owner",
        "btn_msg_admin": "send Admin",
        "btn_back_main": "menu",
        "prompt_msg_owner": "Owner (@y7_krd)",
        "prompt_msg_admin": "Admin (@sqlce / @havalsindoryy)",
        "msg_forwarded": "{target} | {group_link}",
        "msg_forward_fail": "{link} | {group_link}",
        "help_text": (
            "{channel}\n"
            "{zip_name}\n"
            "{max_files}\n"
            "Owner: @y7_krd\n"
            "Admins: @sqlce, @havalsindoryy"
        ),
        "mode_url_msg": "URL to ZIP -> {zip_name}",
        "mode_site_msg": "Website to ZIP ({max_files}) -> {zip_name}",
        "invalid_url": "http:// / https://",
        "working": "{zip_name}",
        "done_url": "{zip_name}",
        "done_site": "{zip_name} ({count}/{max_files})",
        "too_large": "50MB",
        "size_limit_err": "250MB",
        "err_prefix": "{err}",
    },
    "en": {
        "ask_lang": (
            "kurdi badini\n"
            "kurdi sorani\n"
            "arabic\n"
            "english"
        ),
        "btn_lang_badini": "kurdi badini",
        "btn_lang_sorani": "kurdi sorani",
        "btn_lang_ar": "arabic",
        "btn_lang_en": "english",
        "btn_change_lang": "language",
        "join_btn": "join {channel}",
        "check_btn": "verify",
        "not_joined_msg": "{channel}",
        "not_joined_alert": "{channel}",
        "welcome": (
            "{name}\n"
            "{zip_name}\n"
            "URL to ZIP\n"
            "Website to ZIP ({max_files})\n"
            "Owner: @y7_krd | Admins: @sqlce, @havalsindoryy"
        ),
        "btn_url": "URL to ZIP",
        "btn_site": "Website to ZIP",
        "btn_contact": "Owner & Admin",
        "btn_help": "help",
        "contact_menu": (
            "Owner: @y7_krd\n"
            "Admins: @sqlce, @havalsindoryy\n"
            "{group_link}"
        ),
        "btn_dm_owner": "Owner @y7_krd",
        "btn_dm_admin_1": "Admin @sqlce",
        "btn_dm_admin_2": "Admin @havalsindoryy",
        "btn_msg_owner": "send Owner",
        "btn_msg_admin": "send Admin",
        "btn_back_main": "menu",
        "prompt_msg_owner": "Owner (@y7_krd)",
        "prompt_msg_admin": "Admin (@sqlce / @havalsindoryy)",
        "msg_forwarded": "{target} | {group_link}",
        "msg_forward_fail": "{link} | {group_link}",
        "help_text": (
            "{channel}\n"
            "{zip_name}\n"
            "{max_files}\n"
            "Owner: @y7_krd\n"
            "Admins: @sqlce, @havalsindoryy"
        ),
        "mode_url_msg": "URL to ZIP -> {zip_name}",
        "mode_site_msg": "Website to ZIP ({max_files}) -> {zip_name}",
        "invalid_url": "http:// / https://",
        "working": "{zip_name}",
        "done_url": "{zip_name}",
        "done_site": "{zip_name} ({count}/{max_files})",
        "too_large": "50MB",
        "size_limit_err": "250MB",
        "err_prefix": "{err}",
    },
}


def register_user_identity(user):
    if not user:
        return
    uid = user.id
    username = (user.username or "").lstrip("@").lower()
    known_users[uid] = {
        "id": uid,
        "username": username,
        "first_name": user.first_name or "",
    }
    if username in OWNER_HANDLES:
        OWNER_IDS.add(uid)
    if username in ADMIN_HANDLES:
        ADMIN_IDS.add(uid)


def get_lang(user_id: int) -> str:
    return user_lang.get(user_id, "badini")


def t(user_id: int, key: str, **kwargs) -> str:
    lang = get_lang(user_id)
    template = MESSAGES.get(lang, MESSAGES["badini"]).get(
        key, MESSAGES["badini"][key]
    )
    return template.format(
        channel=REQUIRED_CHANNEL,
        zip_name=OUTPUT_ZIP_NAME,
        max_files=MAX_SITE_FILES,
        group_link=LOGAN_GROUP_LINK,
        **kwargs,
    )


def language_keyboard() -> types.InlineKeyboardMarkup:
    markup = types.InlineKeyboardMarkup(row_width=2)
    markup.add(
        types.InlineKeyboardButton("kurdi badini", callback_data="set_lang_badini"),
        types.InlineKeyboardButton("kurdi sorani", callback_data="set_lang_sorani"),
        types.InlineKeyboardButton("arabic", callback_data="set_lang_ar"),
        types.InlineKeyboardButton("english", callback_data="set_lang_en"),
    )
    return markup


def is_user_joined_channel(user_id: int) -> bool:
    try:
        member = bot.get_chat_member(REQUIRED_CHANNEL, user_id)
        return member.status in ("creator", "administrator", "member")
    except Exception:
        return False


def join_channel_keyboard(user_id: int) -> types.InlineKeyboardMarkup:
    markup = types.InlineKeyboardMarkup(row_width=1)
    channel_url = f"https://t.me/{REQUIRED_CHANNEL.lstrip('@')}"
    markup.add(
        types.InlineKeyboardButton(t(user_id, "join_btn"), url=channel_url),
        types.InlineKeyboardButton(t(user_id, "check_btn"), callback_data="check_joined"),
        types.InlineKeyboardButton(t(user_id, "btn_change_lang"), callback_data="open_lang_menu"),
    )
    return markup


def contact_keyboard(user_id: int) -> types.InlineKeyboardMarkup:
    markup = types.InlineKeyboardMarkup(row_width=1)
    markup.add(
        types.InlineKeyboardButton(t(user_id, "btn_dm_owner"), url=OWNER_CONTACT_URL),
        types.InlineKeyboardButton(t(user_id, "btn_dm_admin_1"), url=ADMIN_SQLCE_URL),
        types.InlineKeyboardButton(t(user_id, "btn_dm_admin_2"), url=ADMIN_HAVAL_URL),
        types.InlineKeyboardButton(t(user_id, "btn_msg_owner"), callback_data="msg_to_owner"),
        types.InlineKeyboardButton(t(user_id, "btn_msg_admin"), callback_data="msg_to_admin"),
        types.InlineKeyboardButton(t(user_id, "btn_back_main"), callback_data="back_to_main"),
    )
    return markup


def main_menu_keyboard(user_id: int) -> types.InlineKeyboardMarkup:
    markup = types.InlineKeyboardMarkup(row_width=1)
    markup.add(
        types.InlineKeyboardButton(t(user_id, "btn_url"), callback_data="mode_url_to_zip"),
        types.InlineKeyboardButton(t(user_id, "btn_site"), callback_data="mode_site_to_zip"),
        types.InlineKeyboardButton(t(user_id, "btn_contact"), callback_data="open_contact_menu"),
        types.InlineKeyboardButton(t(user_id, "btn_help"), callback_data="show_help"),
        types.InlineKeyboardButton(t(user_id, "btn_change_lang"), callback_data="open_lang_menu"),
    )
    return markup


def send_language_prompt(chat_id: int, user_id: int):
    bot.send_message(
        chat_id,
        t(user_id, "ask_lang"),
        reply_markup=language_keyboard(),
    )


def ensure_language_and_channel(chat_id: int, user) -> bool:
    register_user_identity(user)
    uid = user.id

    if uid not in user_lang:
        send_language_prompt(chat_id, uid)
        return False

    if not is_user_joined_channel(uid):
        bot.send_message(
            chat_id,
            t(uid, "not_joined_msg"),
            reply_markup=join_channel_keyboard(uid),
        )
        return False

    return True


def is_valid_url(url: str) -> bool:
    try:
        parsed = urllib.parse.urlparse(url.strip())
        return parsed.scheme in ("http", "https") and bool(parsed.netloc)
    except Exception:
        return False


def safe_filename_from_url(url: str, default_name="file.bin") -> str:
    path = urllib.parse.urlparse(url).path
    name = os.path.basename(path)
    name = urllib.parse.unquote(name)
    name = re.sub(r'[\\/*?:"<>|]', "_", name).strip()
    return name if name else default_name


def zip_directory_to_fixed_name(source_dir: str, output_dir: str) -> str:
    out_zip_path = os.path.join(output_dir, OUTPUT_ZIP_NAME)
    with zipfile.ZipFile(out_zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
        for root, _, files in os.walk(source_dir):
            for file in files:
                full_path = os.path.join(root, file)
                rel_path = os.path.relpath(full_path, source_dir)
                zf.write(full_path, rel_path)
    return out_zip_path


def process_url_to_zip(url: str, work_dir: str, user_id: int) -> str:
    raw_dir = os.path.join(work_dir, "raw")
    prepared_dir = os.path.join(work_dir, "package_root")
    os.makedirs(raw_dir, exist_ok=True)
    os.makedirs(prepared_dir, exist_ok=True)

    resp = requests.get(url, headers=HEADERS, stream=True, timeout=60)
    resp.raise_for_status()

    filename = safe_filename_from_url(url, "downloaded_file")
    if "." not in filename:
        ctype = resp.headers.get("Content-Type", "").lower()
        if "zip" in ctype:
            filename += ".zip"
        elif "html" in ctype:
            filename += ".html"
        elif "json" in ctype:
            filename += ".json"

    downloaded_path = os.path.join(raw_dir, filename)
    downloaded_bytes = 0

    with open(downloaded_path, "wb") as f:
        for chunk in resp.iter_content(chunk_size=8192):
            if chunk:
                downloaded_bytes += len(chunk)
                if downloaded_bytes > MAX_DOWNLOAD_BYTES:
                    raise ValueError(t(user_id, "size_limit_err"))
                f.write(chunk)

    if zipfile.is_zipfile(downloaded_path):
        unzip_dir = os.path.join(prepared_dir, "unzipped_files")
        os.makedirs(unzip_dir, exist_ok=True)
        with zipfile.ZipFile(downloaded_path, "r") as zf:
            for member in zf.infolist():
                target_path = os.path.abspath(os.path.join(unzip_dir, member.filename))
                if not target_path.startswith(os.path.abspath(unzip_dir)):
                    continue
                if member.is_dir():
                    os.makedirs(target_path, exist_ok=True)
                else:
                    os.makedirs(os.path.dirname(target_path), exist_ok=True)
                    with zf.open(member, "r") as src, open(target_path, "wb") as dst:
                        dst.write(src.read())
    else:
        os.replace(downloaded_path, os.path.join(prepared_dir, filename))

    return zip_directory_to_fixed_name(prepared_dir, work_dir)


def process_website_to_zip(
    start_url: str, work_dir: str, max_files: int = MAX_SITE_FILES
) -> tuple[str, int]:
    site_dir = os.path.join(work_dir, "website_files")
    os.makedirs(site_dir, exist_ok=True)

    parsed_root = urllib.parse.urlparse(start_url)
    root_domain = parsed_root.netloc

    visited_pages = set()
    visited_assets = set()
    saved_files_count = 0
    page_queue = deque([start_url])
    asset_queue = deque()

    def build_rel_filepath(asset_url: str, default_ext: str = "") -> str:
        p = urllib.parse.urlparse(asset_url)
        clean_path = p.path.lstrip("/")
        if not clean_path or clean_path.endswith("/"):
            clean_path = os.path.join(clean_path, f"index{default_ext or '.html'}")
        parts = [
            re.sub(r'[\\:*?"<>|]', "_", part).strip() or "item"
            for part in clean_path.split("/")
            if part
        ]
        if default_ext and not os.path.splitext(parts[-1])[1]:
            parts[-1] += default_ext
        return os.path.join(p.netloc, *parts)

    def write_binary_file(rel_path: str, content: bytes) -> bool:
        nonlocal saved_files_count
        if saved_files_count >= max_files:
            return False
        full_path = os.path.join(site_dir, rel_path)
        if os.path.exists(full_path):
            return False
        os.makedirs(os.path.dirname(full_path), exist_ok=True)
        with open(full_path, "wb") as f:
            f.write(content)
        saved_files_count += 1
        return True

    while page_queue and len(visited_pages) < MAX_SITE_PAGES and saved_files_count < max_files:
        curr_page = page_queue.popleft()
        if curr_page in visited_pages:
            continue
        visited_pages.add(curr_page)

        try:
            resp = requests.get(curr_page, headers=HEADERS, timeout=25)
            if resp.status_code != 200:
                continue
        except Exception:
            continue

        ctype = resp.headers.get("Content-Type", "").lower()
        if "text/html" in ctype:
            html_rel = build_rel_filepath(curr_page, ".html")
            write_binary_file(html_rel, resp.content)

            soup = BeautifulSoup(resp.text, "html.parser")
            tag_attrs = [
                ("link", "href"),
                ("script", "src"),
                ("img", "src"),
                ("img", "data-src"),
                ("source", "src"),
                ("video", "src"),
                ("audio", "src"),
            ]
            for tag_name, attr_name in tag_attrs:
                for tag in soup.find_all(tag_name):
                    raw_val = tag.get(attr_name)
                    if not raw_val:
                        continue
                    abs_asset = urllib.parse.urljoin(curr_page, raw_val).split("#")[0]
                    ap = urllib.parse.urlparse(abs_asset)
                    if ap.scheme in ("http", "https") and abs_asset not in visited_assets:
                        visited_assets.add(abs_asset)
                        asset_queue.append(abs_asset)

            for link_tag in soup.find_all("a", href=True):
                next_page = urllib.parse.urljoin(curr_page, link_tag["href"]).split("#")[0]
                np = urllib.parse.urlparse(next_page)
                if (
                    np.scheme in ("http", "https")
                    and np.netloc == root_domain
                    and next_page not in visited_pages
                ):
                    if len(visited_pages) + len(page_queue) < MAX_SITE_PAGES:
                        page_queue.append(next_page)
        else:
            asset_queue.append(curr_page)

    while asset_queue and saved_files_count < max_files:
        asset_url = asset_queue.popleft()
        try:
            r = requests.get(asset_url, headers=HEADERS, timeout=20)
            if r.status_code != 200 or len(r.content) > 25 * 1024 * 1024:
                continue
            rel_asset_path = build_rel_filepath(asset_url)
            write_binary_file(rel_asset_path, r.content)
        except Exception:
            continue

    zip_path = zip_directory_to_fixed_name(site_dir, work_dir)
    return zip_path, saved_files_count


def send_main_menu(chat_id: int, user_id: int, first_name: str = ""):
    display_name = first_name or "user"
    bot.send_message(
        chat_id,
        t(user_id, "welcome", name=display_name),
        reply_markup=main_menu_keyboard(user_id),
    )


def forward_user_message_to_staff(sender, role_target: str, text_body: str) -> bool:
    register_user_identity(sender)
    sender_user = f"@{sender.username}" if sender.username else str(sender.id)
    sender_name = sender.first_name or str(sender.id)

    if role_target == "owner":
        staff_line = "Owner: @y7_krd"
        target_ids = set(OWNER_IDS)
        for uid, info in known_users.items():
            if info.get("username") in OWNER_HANDLES:
                target_ids.add(uid)
    else:
        staff_line = "Admins: @sqlce, @havalsindoryy | Owner: @y7_krd"
        target_ids = set(ADMIN_IDS) | set(OWNER_IDS)
        for uid, info in known_users.items():
            if info.get("username") in ADMIN_HANDLES or info.get("username") in OWNER_HANDLES:
                target_ids.add(uid)

    payload = (
        f"{staff_line}\n"
        f"{sender_name} ({sender_user} | {sender.id})\n"
        f"{LOGAN_GROUP_LINK}\n\n"
        f"{text_body}"
    )

    delivered = False
    if LOGAN_GROUP_CHAT_ID:
        try:
            bot.send_message(LOGAN_GROUP_CHAT_ID, payload)
            delivered = True
        except Exception:
            pass

    for rid in target_ids:
        try:
            bot.send_message(rid, payload)
            delivered = True
        except Exception:
            continue

    return delivered


@bot.message_handler(commands=["start"])
def handle_start(message):
    register_user_identity(message.from_user)
    uid = message.from_user.id
    chat_id = message.chat.id

    if uid not in user_lang:
        send_language_prompt(chat_id, uid)
        return

    if not is_user_joined_channel(uid):
        bot.send_message(
            chat_id,
            t(uid, "not_joined_msg"),
            reply_markup=join_channel_keyboard(uid),
        )
        return

    send_main_menu(chat_id, uid, message.from_user.first_name or "")


@bot.message_handler(commands=["lang"])
def handle_lang_cmd(message):
    register_user_identity(message.from_user)
    send_language_prompt(message.chat.id, message.from_user.id)


@bot.message_handler(commands=["contact"])
def handle_contact_cmd(message):
    register_user_identity(message.from_user)
    uid = message.from_user.id
    if not ensure_language_and_channel(message.chat.id, message.from_user):
        return
    bot.send_message(
        message.chat.id,
        t(uid, "contact_menu"),
        reply_markup=contact_keyboard(uid),
    )


@bot.message_handler(commands=["help"])
def handle_help(message):
    register_user_identity(message.from_user)
    uid = message.from_user.id
    if not ensure_language_and_channel(message.chat.id, message.from_user):
        return
    bot.send_message(
        message.chat.id,
        t(uid, "help_text"),
        reply_markup=main_menu_keyboard(uid),
    )


@bot.callback_query_handler(func=lambda call: True)
def handle_callbacks(call):
    register_user_identity(call.from_user)
    uid = call.from_user.id
    chat_id = call.message.chat.id
    data = call.data

    if data == "open_lang_menu":
        bot.answer_callback_query(call.id)
        send_language_prompt(chat_id, uid)
        return

    if data.startswith("set_lang_"):
        chosen = data.replace("set_lang_", "", 1)
        if chosen in LANG_LABELS:
            user_lang[uid] = chosen
            bot.answer_callback_query(call.id, LANG_LABELS[chosen])
            try:
                bot.delete_message(chat_id, call.message.message_id)
            except Exception:
                pass

            if not is_user_joined_channel(uid):
                bot.send_message(
                    chat_id,
                    t(uid, "not_joined_msg"),
                    reply_markup=join_channel_keyboard(uid),
                )
            else:
                send_main_menu(chat_id, uid, call.from_user.first_name or "")
        return

    if uid not in user_lang:
        bot.answer_callback_query(call.id)
        send_language_prompt(chat_id, uid)
        return

    if data == "check_joined":
        if is_user_joined_channel(uid):
            bot.answer_callback_query(call.id, "OK")
            try:
                bot.delete_message(chat_id, call.message.message_id)
            except Exception:
                pass
            send_main_menu(chat_id, uid, call.from_user.first_name or "")
        else:
            bot.answer_callback_query(
                call.id, t(uid, "not_joined_alert"), show_alert=True
            )
        return

    if not is_user_joined_channel(uid):
        bot.answer_callback_query(call.id)
        bot.send_message(
            chat_id,
            t(uid, "not_joined_msg"),
            reply_markup=join_channel_keyboard(uid),
        )
        return

    bot.answer_callback_query(call.id)

    if data == "open_contact_menu":
        bot.send_message(
            chat_id,
            t(uid, "contact_menu"),
            reply_markup=contact_keyboard(uid),
        )
    elif data == "back_to_main":
        pending_contact.pop(uid, None)
        send_main_menu(chat_id, uid, call.from_user.first_name or "")
    elif data == "msg_to_owner":
        pending_contact[uid] = "owner"
        bot.send_message(chat_id, t(uid, "prompt_msg_owner"))
    elif data == "msg_to_admin":
        pending_contact[uid] = "admin"
        bot.send_message(chat_id, t(uid, "prompt_msg_admin"))
    elif data == "mode_url_to_zip":
        pending_contact.pop(uid, None)
        user_modes[uid] = "url_to_zip"
        bot.send_message(chat_id, t(uid, "mode_url_msg"))
    elif data == "mode_site_to_zip":
        pending_contact.pop(uid, None)
        user_modes[uid] = "site_to_zip"
        bot.send_message(chat_id, t(uid, "mode_site_msg"))
    elif data == "show_help":
        bot.send_message(
            chat_id,
            t(uid, "help_text"),
            reply_markup=main_menu_keyboard(uid),
        )


@bot.message_handler(func=lambda m: True, content_types=["text"])
def handle_text(message):
    register_user_identity(message.from_user)
    uid = message.from_user.id
    chat_id = message.chat.id

    if not ensure_language_and_channel(chat_id, message.from_user):
        return

    if uid in pending_contact:
        role_target = pending_contact.pop(uid)
        sent_ok = forward_user_message_to_staff(
            message.from_user, role_target, message.text.strip()
        )
        if sent_ok:
            target_label = "Owner (@y7_krd)" if role_target == "owner" else "Admins (@sqlce, @havalsindoryy)"
            bot.send_message(
                chat_id,
                t(uid, "msg_forwarded", target=target_label),
                reply_markup=main_menu_keyboard(uid),
            )
        else:
            link = OWNER_CONTACT_URL if role_target == "owner" else ADMIN_SQLCE_URL
            bot.send_message(
                chat_id,
                t(uid, "msg_forward_fail", link=link),
                reply_markup=main_menu_keyboard(uid),
            )
        return

    url_text = message.text.strip()
    if not is_valid_url(url_text):
        bot.send_message(
            chat_id,
            t(uid, "invalid_url"),
            reply_markup=main_menu_keyboard(uid),
        )
        return

    mode = user_modes.get(uid, "url_to_zip")
    status_msg = bot.send_message(chat_id, t(uid, "working"))

    try:
        with tempfile.TemporaryDirectory() as tmp_dir:
            if mode == "url_to_zip":
                zip_path = process_url_to_zip(url_text, tmp_dir, uid)
                caption = t(uid, "done_url")
            else:
                zip_path, file_count = process_website_to_zip(
                    url_text, tmp_dir, max_files=MAX_SITE_FILES
                )
                caption = t(uid, "done_site", count=file_count)

            size_bytes = os.path.getsize(zip_path)
            if size_bytes > 49 * 1024 * 1024:
                bot.edit_message_text(
                    t(uid, "too_large"),
                    chat_id,
                    status_msg.message_id,
                )
                return

            with open(zip_path, "rb") as f_doc:
                bot.send_document(
                    chat_id,
                    f_doc,
                    visible_file_name=OUTPUT_ZIP_NAME,
                    caption=caption,
                    reply_markup=main_menu_keyboard(uid),
                )

            try:
                bot.delete_message(chat_id, status_msg.message_id)
            except Exception:
                pass

    except Exception as err:
        bot.edit_message_text(
            t(uid, "err_prefix", err=str(err)),
            chat_id,
            status_msg.message_id,
            reply_markup=main_menu_keyboard(uid),
        )


if __name__ == "__main__":
    print(f"Starting bot ({OUTPUT_ZIP_NAME})...")
    bot.infinity_polling(skip_pending=True)
