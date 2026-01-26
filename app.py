import base64
import gc
import io
import os
import textwrap
import time

import streamlit as st
import streamlit.components.v1 as components
from PIL import Image, ImageColor, ImageDraw, ImageFont, ImageOps

from shared_config import (
    APP_TITLE,
    BAD_WORDS,
    JPEG_QUALITY,
    MAX_UPLOAD_MB,
    SCENE_CONFIG,
    THEME_COLORS,
)

APP_TITLE = "丢了么-寻宠寻物海报生成器"
LOGO_URL = "https://fastly.jsdelivr.net/gh/711stoner/pet-home@main/assets/logo.png"

st.set_page_config(
    page_title="寻宠启事生成器 - mememeeme.mom - 免费找猫找狗海报制作",
    layout="centered",
    initial_sidebar_state="collapsed",
    page_icon=LOGO_URL,
)
st.markdown(
    """
    <style>
    #MainMenu {visibility: hidden !important;}
    footer {visibility: hidden !important;}
    .stAppDeployButton {display: none !important;}
    [data-testid="stHeader"] { background-color: rgba(0,0,0,0); visibility: visible !important; pointer-events: auto !important; }
    .stButton>button { width: 100%; border-radius: 20px; height: 3em; }
    h1 { text-align: center; }
    [data-testid="stFileUploaderDropzone"] div div small { display: none !important; }
    [data-testid="stFileUploaderDropzone"] div div span { display: none !important; }
    [data-testid="stFileUploaderDropzone"] button { font-size: 0 !important; }
    [data-testid="stFileUploaderDropzone"] button::after { content: "选择文件"; font-size: 14px; }
    [data-testid="stFileUploader"] button,
    .stButton>button {
      background: #ff7a00 !important;
      color: #ffffff !important;
      border: 2px solid #ff7a00 !important;
      box-shadow: 0 6px 16px rgba(255, 122, 0, 0.25) !important;
      font-weight: 700 !important;
    }
    [data-testid="stFileUploader"] button:hover { filter: brightness(0.95); }
    [data-testid="stFileUploaderDropzone"] {
      border: 2px dashed rgba(255, 122, 0, 0.65) !important;
      background: rgba(255, 122, 0, 0.08) !important;
    }
    [data-testid="stFileUploader"],
    [data-testid="stFileUploader"] * {
      pointer-events: auto !important;
      touch-action: manipulation;
    }
    [data-testid="stFileUploader"] {
      position: relative;
      z-index: 1003;
    }
    .mobile-tip { display: none; }
    .mobile-only { display: none; }
    @media (max-width: 768px) {
      .mobile-tip { display: block; }
      .mobile-only { display: block; }
    }
    .stImage img { pointer-events: auto !important; }
    button[kind="headerNoContext"],
    button[data-testid="stSidebarCollapse"],
    [data-testid="collapsedControl"],
    [data-testid="stSidebarCollapsedControl"],
    [data-testid="stSidebarCollapse"],
    [data-testid="stSidebarExpand"] {
      visibility: visible !important;
      display: flex !important;
      opacity: 1 !important;
      pointer-events: auto !important;
    }
    @media (min-width: 769px) {
      [data-testid="collapsedControl"] { display: none !important; }
      [data-testid="stSidebarCollapsedControl"] { display: none !important; }
      [data-testid="stSidebarResizer"] { display: none !important; }
      [data-testid="stSidebarNav"] { display: none !important; }
      [data-testid="stToolbar"] { display: none !important; }
      section[data-testid="stSidebar"] { display: block !important; visibility: visible !important; transform: none !important; border-right: 0 !important; }
      section[data-testid="stSidebar"] > div { min-width: 260px !important; color: #111 !important; }
    }

    @media (max-width: 768px) {
      .main .block-container { padding-top: 3.5rem !important; padding-left: 1rem !important; padding-right: 1rem !important; }
      [data-testid="stSidebarResizer"],
      [data-testid="stSidebarNav"] { display: none !important; }
      [data-testid="stToolbar"] { display: flex !important; }
      section[data-testid="stSidebar"] {
        position: fixed !important;
        top: 0;
        left: 0;
        height: 100vh !important;
        width: 85vw !important;
        max-width: 85vw !important;
        background-color: #1E1E1E !important;
        color: #FFFFFF !important;
        border-right: 0 !important;
        box-shadow: none !important;
        transform: translateX(-100%) !important;
        transition: none !important;
        z-index: 1001;
      }
      section[data-testid="stSidebar"][aria-expanded="true"] {
        transform: translateX(0) !important;
        box-shadow: 0 0 0 100vmax rgba(0, 0, 0, 0.35) !important;
      }
      section[data-testid="stSidebar"][aria-expanded="false"] * { visibility: hidden !important; }
      section[data-testid="stSidebar"] label,
      section[data-testid="stSidebar"] .stMarkdown,
      section[data-testid="stSidebar"] span { color: #EEEEEE !important; }
      section[data-testid="stSidebar"] img { max-width: 100px !important; margin: 0 auto 12px; display: block; }
      section[data-testid="stSidebar"][aria-expanded="true"] ~ section.main {
        filter: blur(5px);
        pointer-events: none;
        visibility: hidden;
      }
      h1 { font-size: 1.8rem !important; line-height: 1.2 !important; margin-top: 0 !important; }
      [data-testid="collapsedControl"],
      button[kind="headerNoContext"],
      button[data-testid="stSidebarCollapse"] {
        position: fixed !important;
        top: 0.75rem !important;
        left: 0.75rem !important;
        z-index: 1002 !important;
        background: #1E1E1E !important;
        color: #FFFFFF !important;
        border: 0 !important;
        filter: none !important;
        width: 40px !important;
        height: 40px !important;
      }
      section.main { margin-left: 0 !important; }
      [data-testid="stAppViewContainer"] { flex-direction: column !important; }
    }
    </style>
    """,
    unsafe_allow_html=True,
)
st.markdown(
    """
    <script>
      (function() {
        if (window.__mobileSidebarInit) { return; }
        window.__mobileSidebarInit = true;
        const tryCollapse = () => {
          if (window.innerWidth > 768) { return false; }
          const sidebar = document.querySelector('section[data-testid="stSidebar"]');
          if (!sidebar) { return false; }
          if (sidebar.getAttribute("aria-expanded") === "true") {
            const btn = document.querySelector('button[data-testid="stSidebarCollapse"]')
              || document.querySelector('[data-testid="collapsedControl"] button')
              || document.querySelector('button[kind="headerNoContext"]');
            if (btn) { btn.click(); return true; }
            sidebar.setAttribute("aria-expanded", "false");
            sidebar.style.transform = "translateX(-100%)";
            return true;
          }
          return false;
        };
        const attempt = () => { tryCollapse(); };
        setTimeout(attempt, 50);
        setTimeout(attempt, 200);
        setTimeout(attempt, 500);
        if (!tryCollapse()) {
          const observer = new MutationObserver(() => {
            if (tryCollapse()) { observer.disconnect(); }
          });
          observer.observe(document.body, { childList: true, subtree: true });
          setTimeout(() => observer.disconnect(), 5000);
        }
      })();
    </script>
    """,
    unsafe_allow_html=True,
)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = BASE_DIR if os.path.exists(os.path.join(BASE_DIR, "shared_config.py")) else os.path.dirname(BASE_DIR)
FONT_PATH = os.path.join(BASE_DIR, "myfont.ttf")
MAX_UPLOAD_BYTES = MAX_UPLOAD_MB * 1024 * 1024


def ensure_sitemap():
    sitemap_path = os.path.join(ROOT_DIR, "sitemap.xml")
    content = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        "  <url>\n"
        "    <loc>https://mememeeme.mom/</loc>\n"
        "  </url>\n"
        "</urlset>\n"
    )
    try:
        with open(sitemap_path, "w", encoding="utf-8") as handle:
            handle.write(content)
    except OSError:
        pass


ensure_sitemap()


def hex_to_rgb(hex_color):
    return ImageColor.getrgb(hex_color)


def lighten(color, amount=0.9):
    return tuple(int(c + (255 - c) * amount) for c in color)


def measure_text(draw, text, font):
    bbox = draw.textbbox((0, 0), text, font=font)
    return bbox[2] - bbox[0]


def wrap_text(draw, text, font, max_width):
    lines = []
    current = ""
    for ch in text:
        test = current + ch
        if measure_text(draw, test, font) > max_width and current:
            lines.append(current)
            current = ch
        else:
            current = test
    if current:
        lines.append(current)
    return lines


def wrap_text_chars(draw, text, font, max_width):
    if not text:
        return []
    sample_width = measure_text(draw, "测", font)
    if sample_width <= 0:
        sample_width = getattr(font, "size", 12)
    max_chars = max(1, int(max_width / sample_width))
    lines = textwrap.wrap(text, width=max_chars, break_long_words=True, break_on_hyphens=False)
    wrapped = []
    for line in lines:
        if measure_text(draw, line, font) <= max_width:
            wrapped.append(line)
        else:
            wrapped.extend(wrap_text(draw, line, font, max_width))
    return wrapped


def limit_lines(lines, max_lines, draw, font, max_width):
    if max_lines <= 0:
        return []
    if len(lines) <= max_lines:
        return lines
    lines = lines[:max_lines]
    last = lines[-1]
    ellipsis = "..."
    while last and measure_text(draw, last + ellipsis, font) > max_width:
        last = last[:-1]
    lines[-1] = (last + ellipsis) if last else ellipsis
    return lines


def ellipsize_text(draw, text, font, max_width):
    if measure_text(draw, text, font) <= max_width:
        return text
    ellipsis = "..."
    trimmed = text
    while trimmed and measure_text(draw, trimmed + ellipsis, font) > max_width:
        trimmed = trimmed[:-1]
    return (trimmed + ellipsis) if trimmed else ellipsis


def clamp_text(text, max_len=200):
    if not text:
        return ""
    return text[:max_len]


def format_reward_text(raw_text):
    digits = "".join(ch for ch in raw_text if ch.isdigit())
    if digits:
        amount = f"{int(digits)}元"
        return f"提供线索或暂为收留，爱心酬谢：{amount}"
    return "提供线索或暂为收留，十分感谢"


def fit_text_font(draw, text, base_size, max_width, min_scale=0.7):
    size = base_size
    min_size = max(10, int(base_size * min_scale))
    font = load_font(FONT_PATH, size)
    while size > min_size and measure_text(draw, text, font) > max_width:
        size -= 1
        font = load_font(FONT_PATH, size)
    return font


def draw_lines(draw, lines, x, y, font, fill, line_height):
    for line in lines:
        draw.text((x, y), line, fill=fill, font=font)
        y += line_height
    return y


def draw_centered_lines(draw, lines, center_x, y, font, fill, line_height, min_x, max_x):
    for line in lines:
        line_w = measure_text(draw, line, font)
        line_x = center_x - line_w / 2
        line_x = max(min_x, min(max_x - line_w, line_x))
        draw.text((line_x, y), line, fill=fill, font=font)
        y += line_height
    return y


def draw_centered_lines(draw, lines, center_x, y, font, fill, line_height, min_x, max_x):
    for line in lines:
        line_w = measure_text(draw, line, font)
        line_x = center_x - line_w / 2
        line_x = max(min_x, min(max_x - line_w, line_x))
        draw.text((line_x, y), line, fill=fill, font=font)
        y += line_height
    return y


def draw_coin_icon(draw, center, radius, fill, outline):
    cx, cy = center
    x0 = int(cx - radius)
    y0 = int(cy - radius)
    x1 = int(cx + radius)
    y1 = int(cy + radius)
    draw.ellipse([x0, y0, x1, y1], fill=fill, outline=outline)
    inner_r = int(radius * 0.6)
    draw.ellipse(
        [int(cx - inner_r), int(cy - inner_r), int(cx + inner_r), int(cy + inner_r)],
        outline=outline,
    )
    line_h = int(inner_r * 0.6)
    draw.line([int(cx), int(cy - line_h), int(cx), int(cy + line_h)], fill=outline)


def to_filelike(source):
    if isinstance(source, (bytes, bytearray)):
        return io.BytesIO(source)
    return source


def safe_open_image(file_obj):
    file_obj = to_filelike(file_obj)
    img = Image.open(file_obj)
    img = ImageOps.exif_transpose(img)
    if img.mode in ("RGBA", "P"):
        background = Image.new("RGB", img.size, (255, 255, 255))
        mask = img.split()[3] if img.mode == "RGBA" else None
        background.paste(img, mask=mask)
        return background
    return img.convert("RGB")


def process_image(uploaded_file, max_width=1000):
    img = safe_open_image(uploaded_file)
    if img.width > max_width:
        ratio = max_width / img.width
        new_size = (max_width, int(img.height * ratio))
        resample = Image.Resampling.LANCZOS if hasattr(Image, "Resampling") else Image.LANCZOS
        img = img.resize(new_size, resample)
    return img


@st.cache_data(show_spinner=False)
def compress_image_bytes(raw_bytes, max_width=1000, quality=JPEG_QUALITY):
    img = process_image(raw_bytes, max_width=max_width)
    buffer = io.BytesIO()
    img.save(buffer, format="JPEG", quality=quality, optimize=True)
    data = buffer.getvalue()
    buffer.close()
    return data


def find_bad_words(text):
    hits = []
    if not text:
        return hits
    for word in BAD_WORDS:
        if word in text:
            hits.append(word)
    return hits


@st.cache_resource(show_spinner=False)
def load_font(font_path, size):
    return ImageFont.truetype(font_path, size)


def validate_upload(uploaded_file, label, key):
    if uploaded_file is None:
        return None
    file_sig = f"{uploaded_file.name}:{uploaded_file.size}"
    sig_key = f"upload_sig_{key}"
    bytes_key = f"upload_bytes_{key}"
    done_key = f"upload_done_{key}"
    if st.session_state.get(sig_key) == file_sig and st.session_state.get(bytes_key):
        return st.session_state[bytes_key]
    progress = st.progress(0)
    progress.progress(20)
    try:
        data = uploaded_file.getvalue()
    except Exception:
        progress.empty()
        st.error(f"{label}读取失败，请重新上传。")
        st.stop()
    progress.progress(70)
    size_mb = len(data) / (1024 * 1024)
    if len(data) > MAX_UPLOAD_BYTES:
        progress.empty()
        st.error(f"{label}过大（{size_mb:.1f}MB），请重新上传（{MAX_UPLOAD_MB}MB 以内）。")
        st.stop()
    progress.progress(100)
    progress.empty()
    st.session_state[sig_key] = file_sig
    st.session_state[bytes_key] = data
    if st.session_state.get(done_key) != file_sig:
        st.success(f"{label}上传完成（{size_mb:.1f}MB）")
        st.session_state[done_key] = file_sig
    return data


@st.cache_data(show_spinner=False)
def render_poster(
    scene_choice,
    main_color,
    poster_title,
    name_prefix,
    name,
    phone,
    features,
    lost_info,
    reward,
    pet_photo_bytes,
    qr_code_bytes,
):
    conf = SCENE_CONFIG[scene_choice]
    W, H = conf["size"]
    max_text_lines = conf.get("max_text_lines", 8)
    main_rgb = hex_to_rgb(main_color)
    bg_rgb = lighten(main_rgb, 0.9)

    img = process_image(pet_photo_bytes, max_width=W)
    img_w, img_h = img.size
    dummy_draw = ImageDraw.Draw(Image.new("RGB", (10, 10)))
    reward_message = format_reward_text(reward)

    def layout_fits(scale):
        font_title = load_font(FONT_PATH, max(14, int(W * conf["title_scale"] * scale)))
        font_mid = load_font(FONT_PATH, max(11, int(W * conf["content_scale"] * scale)))
        font_small = load_font(FONT_PATH, max(10, int(W * conf["small_scale"] * scale)))

        margin = max(60, int(W * conf["margin_ratio"]))
        title_bar_h = int(H * conf["title_bar_ratio"])
        line_height = int(font_small.size * 1.6)
        photo_text_gap = line_height * 2
        section_gap = int(font_small.size * 0.6)
        name_line_h = int(font_mid.size * 1.6)
        phone_line_h = int(font_mid.size * 1.7)

        info_dot_r = max(4, int(font_mid.size * 0.22))
        info_gap = int(font_mid.size * 0.4)
        info_text_x = margin + info_dot_r * 2 + info_gap

        reward_bar_h = int(font_mid.size * 1.8)
        footer_gap = int(font_small.size * 0.8)
        reward_bar_y = None

        footer_bottom = H - margin
        reward_bar_y = footer_bottom - reward_bar_h
        footer_bottom = reward_bar_y
        if qr_code_bytes:
            footer_bottom -= footer_gap

        qr_block_top = None
        qr_block_x = None
        qr_size = int(W * conf["qr_ratio"])
        qr_block_pad = max(10, int(font_small.size * 0.6))
        qr_label_h = int(font_small.size * 1.2)
        qr_block_w = qr_size + qr_block_pad * 2
        qr_block_h = qr_size + qr_label_h + qr_block_pad * 3
        if qr_code_bytes:
            max_qr_size = int(footer_bottom - margin - (qr_label_h + qr_block_pad * 3))
            max_qr_size = max(40, max_qr_size)
            qr_size = min(qr_size, max_qr_size)
            qr_block_w = qr_size + qr_block_pad * 2
            qr_block_h = qr_size + qr_label_h + qr_block_pad * 3
            qr_block_top = footer_bottom - qr_block_h
            qr_block_x = W - margin - qr_block_w

        text_right = W - margin
        qr_text_gap = int(font_small.size * 1.2)
        if qr_block_x is not None:
            text_right = min(text_right, qr_block_x - qr_text_gap)
        text_width = max(80, text_right - info_text_x)

        max_text_y = H - margin
        if reward_bar_y is not None:
            max_text_y = min(max_text_y, reward_bar_y - margin)

        image_bottom_limit = H - margin
        if reward_bar_y is not None:
            image_bottom_limit = min(image_bottom_limit, reward_bar_y - margin)
        if qr_block_top is not None:
            image_bottom_limit = min(image_bottom_limit, qr_block_top - margin)

        img_max_h = int(H * conf["image_ratio"])
        photo_y = title_bar_h + margin
        max_img_h = max(80, image_bottom_limit - photo_y)
        img_max_h = min(img_max_h, max_img_h)

        features_text = clamp_text(features, 200)
        lost_text = clamp_text(lost_info, 200)
        has_features = bool(features_text.strip())
        has_lost = bool(lost_text.strip())
        gap_after_phone = section_gap if (has_features or has_lost) else 0
        gap_between_blocks = section_gap if (has_features and has_lost) else 0
        reward_gap = section_gap
        base_lines = 4 if has_features and has_lost else 3 if (has_features or has_lost) else 0
        min_lines = base_lines + 1
        min_text_space = min_lines * line_height + gap_between_blocks + reward_gap
        base_text_start = (
            title_bar_h
            + margin
            + img_max_h
            + int(margin * 0.6)
            + name_line_h
            + phone_line_h
            + gap_after_phone
            + photo_text_gap
        )
        available_space = max_text_y - base_text_start - gap_between_blocks - reward_gap
        if min_text_space > 0 and available_space < min_text_space:
            deficit = min_text_space - available_space
            min_img_h = int(H * 0.2)
            img_max_h = max(min_img_h, img_max_h - deficit)

        img_h_final = img_max_h

        text_y = (
            photo_y
            + img_h_final
            + int(margin * 0.6)
            + name_line_h
            + phone_line_h
            + gap_after_phone
            + photo_text_gap
        )
        available_lines = max(0, int((max_text_y - text_y - gap_between_blocks - reward_gap) / line_height))

        features_lines = (
            wrap_text_chars(dummy_draw, f"特征：{features_text}", font_small, text_width)
            if has_features
            else []
        )
        lost_lines = (
            wrap_text_chars(dummy_draw, f"走失：{lost_text}", font_small, text_width)
            if has_lost
            else []
        )
        total_lines = len(features_lines) + len(lost_lines)
        desired_lines = max(min(total_lines + 1, max_text_lines), min_lines)

        return available_lines >= desired_lines, font_title, font_mid, font_small

    font_title = font_mid = font_small = None
    for scale in (1.0, 0.95, 0.9, 0.85, 0.8, 0.75, 0.7, 0.65):
        fits, font_title, font_mid, font_small = layout_fits(scale)
        if fits:
            break

    canvas = Image.new("RGB", (W, H), bg_rgb)
    draw = ImageDraw.Draw(canvas)

    margin = max(60, int(W * conf["margin_ratio"]))
    title_bar_h = int(H * conf["title_bar_ratio"])
    line_height = int(font_small.size * 1.6)
    photo_text_gap = line_height * 2
    section_gap = int(font_small.size * 0.6)
    name_line_h = int(font_mid.size * 1.6)
    phone_line_h = int(font_mid.size * 1.7)

    info_dot_r = max(4, int(font_mid.size * 0.22))
    info_gap = int(font_mid.size * 0.4)
    info_text_x = margin + info_dot_r * 2 + info_gap
    text_left = info_text_x
    text_right = W - margin
    image_center_x = margin + (W - margin * 2) / 2

    reward_bar_h = int(font_mid.size * 1.8)
    footer_gap = int(font_small.size * 0.8)
    reward_bar_y = None

    footer_bottom = H - margin
    reward_bar_y = footer_bottom - reward_bar_h
    footer_bottom = reward_bar_y
    if qr_code_bytes:
        footer_bottom -= footer_gap

    qr_block_top = None
    qr_block_x = None
    qr_size = int(W * conf["qr_ratio"])
    qr_block_pad = max(10, int(font_small.size * 0.6))
    qr_label_h = int(font_small.size * 1.2)
    qr_block_w = qr_size + qr_block_pad * 2
    qr_block_h = qr_size + qr_label_h + qr_block_pad * 3
    if qr_code_bytes:
        max_qr_size = int(footer_bottom - margin - (qr_label_h + qr_block_pad * 3))
        max_qr_size = max(40, max_qr_size)
        qr_size = min(qr_size, max_qr_size)
        qr_block_w = qr_size + qr_block_pad * 2
        qr_block_h = qr_size + qr_label_h + qr_block_pad * 3
        qr_block_top = footer_bottom - qr_block_h
        qr_block_x = W - margin - qr_block_w

    text_right = W - margin
    qr_text_gap = int(font_small.size * 1.2)
    if qr_block_x is not None:
        text_right = min(text_right, qr_block_x - qr_text_gap)
    text_width = max(80, text_right - text_left)

    max_text_y = H - margin
    if reward_bar_y is not None:
        max_text_y = min(max_text_y, reward_bar_y - margin)

    image_bottom_limit = H - margin
    if reward_bar_y is not None:
        image_bottom_limit = min(image_bottom_limit, reward_bar_y - margin)
    if qr_block_top is not None:
        image_bottom_limit = min(image_bottom_limit, qr_block_top - margin)

    draw.rectangle([0, 0, W, title_bar_h], fill=main_rgb)
    draw.text((W / 2, title_bar_h / 2), poster_title, fill="white", font=font_title, anchor="mm")

    resample = Image.Resampling.LANCZOS if hasattr(Image, "Resampling") else Image.LANCZOS
    photo_y = title_bar_h + margin
    img_max_h = int(H * conf["image_ratio"])
    max_img_h = max(80, image_bottom_limit - photo_y)
    img_max_h = min(img_max_h, max_img_h)
    has_features = bool(features.strip())
    has_lost = bool(lost_info.strip())
    gap_after_phone = section_gap if (has_features or has_lost) else 0
    gap_between_blocks = section_gap if (has_features and has_lost) else 0
    reward_gap = section_gap
    base_lines = 4 if has_features and has_lost else 3 if (has_features or has_lost) else 0
    min_lines = base_lines + 1
    min_text_space = min_lines * line_height + gap_between_blocks + reward_gap
    base_text_start = (
        title_bar_h
        + margin
        + img_max_h
        + int(margin * 0.6)
        + name_line_h
        + phone_line_h
        + gap_after_phone
        + photo_text_gap
    )
    available_space = max_text_y - base_text_start - gap_between_blocks - reward_gap
    if min_text_space > 0 and available_space < min_text_space:
        deficit = min_text_space - available_space
        min_img_h = int(H * 0.2)
        img_max_h = max(min_img_h, img_max_h - deficit)

    target_w = W - margin * 2
    img = ImageOps.contain(img, (target_w, img_max_h), method=resample)
    img_x = margin + (target_w - img.size[0]) // 2
    img_y = photo_y + (img_max_h - img.size[1]) // 2
    canvas.paste(img, (int(img_x), int(img_y)))

    text_y = photo_y + img.size[1] + int(margin * 0.6) + photo_text_gap
    name_text = ellipsize_text(draw, f"{name_prefix}：{name}", font_mid, text_width)
    name_bbox = draw.textbbox((0, text_y), name_text, font=font_mid)
    name_center_y = (name_bbox[1] + name_bbox[3]) / 2
    dot_cy = name_center_y
    name_line_x = margin
    draw.ellipse(
        [name_line_x, dot_cy - info_dot_r, name_line_x + info_dot_r * 2, dot_cy + info_dot_r],
        fill=main_rgb,
    )
    draw.text((name_line_x + info_dot_r * 2 + info_gap, text_y), name_text, fill="black", font=font_mid)
    text_y += name_line_h

    phone_text = ellipsize_text(draw, f"电话：{phone}", font_mid, text_width)
    phone_bbox = draw.textbbox((0, text_y), phone_text, font=font_mid)
    phone_center_y = (phone_bbox[1] + phone_bbox[3]) / 2
    dot_cy = phone_center_y
    phone_line_x = margin
    draw.ellipse(
        [phone_line_x, dot_cy - info_dot_r, phone_line_x + info_dot_r * 2, dot_cy + info_dot_r],
        fill=main_rgb,
    )
    draw.text((phone_line_x + info_dot_r * 2 + info_gap, text_y), phone_text, fill=main_rgb, font=font_mid)
    text_y += phone_line_h

    text_y += gap_after_phone
    available_lines = max(0, int((max_text_y - text_y - gap_between_blocks - reward_gap) / line_height))
    features_lines = wrap_text_chars(draw, f"特征：{features}", font_small, text_width) if has_features else []
    lost_lines = wrap_text_chars(draw, f"走失：{lost_info}", font_small, text_width) if has_lost else []

    if has_features and has_lost:
        reserved_for_lost = 1 if available_lines > 1 else 0
        features_lines = limit_lines(features_lines, max(0, available_lines - reserved_for_lost), draw, font_small, text_width)
        remaining = available_lines - len(features_lines)
        lost_lines = limit_lines(lost_lines, remaining, draw, font_small, text_width)
    elif has_features:
        features_lines = limit_lines(features_lines, available_lines, draw, font_small, text_width)
        lost_lines = []
    else:
        features_lines = []
        lost_lines = limit_lines(lost_lines, available_lines, draw, font_small, text_width)

    text_y = draw_lines(draw, features_lines, text_left, text_y, font_small, "black", line_height)
    if gap_between_blocks and lost_lines:
        text_y += gap_between_blocks
    text_y = draw_lines(draw, lost_lines, text_left, text_y, font_small, "black", line_height)

    reward_message = format_reward_text(reward)
    text_y += reward_gap
    bar_fill = lighten(main_rgb, 0.2)
    draw.rectangle([margin, reward_bar_y, W - margin, reward_bar_y + reward_bar_h], fill=bar_fill)
    bar_pad = int(font_mid.size * 0.6)
    max_reward_text_w = W - margin * 2 - bar_pad * 2
    reward_font = fit_text_font(draw, reward_message, font_mid.size, max_reward_text_w, min_scale=0.6)
    reward_text = ellipsize_text(draw, reward_message, reward_font, max_reward_text_w)
    draw.text(
        (W / 2, reward_bar_y + reward_bar_h / 2),
        reward_text,
        fill="white",
        font=reward_font,
        anchor="mm",
    )

    if qr_code_bytes:
        qr_block_y = int(qr_block_top)
        qr_block_x = int(qr_block_x)
        draw.rectangle(
            [qr_block_x, qr_block_y, qr_block_x + qr_block_w, qr_block_y + qr_block_h],
            fill=(255, 255, 255),
            outline=(220, 220, 220),
        )
        label_y = qr_block_y + qr_block_pad + qr_label_h / 2
        draw.text((qr_block_x + qr_block_w / 2, label_y), "扫码联系", fill="black", font=font_small, anchor="mm")

        qr = process_image(qr_code_bytes)
        qr.thumbnail((qr_size, qr_size), resample)
        qr_area_y = qr_block_y + qr_block_pad * 2 + qr_label_h
        qr_area_h = qr_size
        qr_x = qr_block_x + (qr_block_w - qr.size[0]) / 2
        qr_y = qr_area_y + (qr_area_h - qr.size[1]) / 2
        canvas.paste(qr, (int(qr_x), int(qr_y)))

    img_byte = io.BytesIO()
    canvas.save(
        img_byte,
        format="JPEG",
        quality=JPEG_QUALITY,
        optimize=False,
        subsampling=0,
    )
    data = img_byte.getvalue()

    del img, canvas, draw
    if qr_code_bytes:
        del qr
    gc.collect()
    return data


st.title(APP_TITLE)

if "first_run" not in st.session_state:
    st.markdown(
        """
        <div class="mobile-only" style="background:#eef5ff;border:1px solid #cfe0ff;border-radius:10px;padding:10px 12px;margin:6px 0 12px;color:#1b3a7a;font-weight:600;">
          👈 手机用户请点击左上角箭头，展开侧边栏开始制作！
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.session_state["first_run"] = True
    st.markdown(
        """
        <script>
          (function() {
            if (window.innerWidth > 768) { return; }
            const sidebar = document.querySelector('section[data-testid="stSidebar"]');
            if (sidebar) {
              sidebar.setAttribute("aria-expanded", "false");
              sidebar.style.transform = "translateX(-100%)";
            }
            const btn = document.querySelector('button[data-testid="stSidebarCollapse"]')
              || document.querySelector('[data-testid="collapsedControl"] button')
              || document.querySelector('button[kind="headerNoContext"]');
            if (btn) { btn.click(); }
          })();
        </script>
        """,
        unsafe_allow_html=True,
    )

if "preview_notice" not in st.session_state:
    st.session_state["preview_notice"] = False

st.markdown(
    """
<style>
@media (max-width: 768px) {
  .block-container { padding: 1rem 0.8rem 2rem; }
  section[data-testid="stSidebar"] { width: 85vw !important; max-width: 85vw !important; }
  section[data-testid="stSidebar"] > div { padding: 0.5rem 0.75rem; }
  .stTextInput input, .stTextArea textarea, .stSelectbox select { font-size: 16px; }
  .stDownloadButton button { width: 100%; }
}
section[data-testid="stSidebar"] [data-testid="stRadio"] > div {
  display: flex;
  gap: 0.9rem;
  margin-top: 0.25rem;
}
section[data-testid="stSidebar"] [data-testid="stRadio"] label {
  flex: 1;
  margin: 0.15rem 0;
  border-radius: 999px;
  padding: 0.65rem 0.9rem;
  border: 2px solid rgba(30, 136, 229, 0.35);
  color: var(--app-text);
  font-weight: 700;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 0.45rem;
  position: relative;
}
@media (max-width: 768px) {
  section[data-testid="stSidebar"] [data-testid="stRadio"] label {
    color: #ffffff !important;
  }
  section[data-testid="stSidebar"] [data-testid="stRadio"] label span {
    color: #ffffff !important;
  }
  section[data-testid="stSidebar"] [data-testid="stRadio"] label div,
  section[data-testid="stSidebar"] [data-testid="stRadio"] label p,
  section[data-testid="stSidebar"] [data-testid="stRadio"] label strong {
    color: #ffffff !important;
  }
}
section[data-testid="stSidebar"] [data-testid="stRadio"] label:has(input:checked) {
  border-color: #1e88e5;
}
section[data-testid="stSidebar"] [data-testid="stRadio"] label input {
  appearance: none;
  -webkit-appearance: none;
  position: absolute;
  opacity: 0;
  width: 0;
  height: 0;
}
section[data-testid="stSidebar"] [data-testid="stRadio"] label::before {
  content: "";
  width: 18px;
  height: 18px;
  border: 2px solid #000000;
  border-radius: 50%;
  background: #ffffff;
  display: inline-block;
  flex: 0 0 18px;
}
section[data-testid="stSidebar"] [data-testid="stRadio"] label:has(input:checked)::before {
  box-shadow: inset 0 0 0 4px #000000;
}
</style>
""",
    unsafe_allow_html=True,
)

with st.sidebar:
    mode_choice = st.radio("选择模式", ["🐶 寻宠启事", "👜 失物招领"])
    is_lost_mode = mode_choice == "👜 失物招领"
    name_label = "物品名称" if is_lost_mode else "宠物名字"
    features_label = "物品特征" if is_lost_mode else "特征描述"
    name_default = "黑色钱包" if is_lost_mode else "大宝"
    features_default = "黑色皮夹，有身份证" if is_lost_mode else "左耳有缺口，穿红色衣服"
    poster_title = "失 物 招 领" if is_lost_mode else "寻 宠 启 事"
    name_prefix = "物品" if is_lost_mode else "名字"

    st.divider()
    st.header("📍 使用场景")
    scene_options = list(SCENE_CONFIG.keys())
    default_scene = "手机长图 (社媒)"
    default_index = scene_options.index(default_scene) if default_scene in scene_options else 0
    scene_choice = st.selectbox("选择你要用在哪里", scene_options, index=default_index)
    conf = SCENE_CONFIG[scene_choice]

    st.header("🎨 主题设置")
    theme_label = st.selectbox("主题色", list(THEME_COLORS.keys()))
    main_color = THEME_COLORS[theme_label]

    pet_photo_label = "上传物品主图" if is_lost_mode else "上传宠物主图"
    pet_photo = st.file_uploader(
        pet_photo_label,
        type=["jpg", "jpeg", "png"],
        help=f"最大 {MAX_UPLOAD_MB}MB",
    )
    st.caption("如点击无反应，请允许浏览器访问照片/文件权限。")
    st.caption(f"单张图片最大 {MAX_UPLOAD_MB}MB")
    qr_code = st.file_uploader(
        "上传微信二维码 (选填)",
        type=["jpg", "jpeg", "png"],
        help=f"最大 {MAX_UPLOAD_MB}MB",
    )
    st.caption("如点击无反应，请允许浏览器访问照片/文件权限。")
    st.caption(f"单张图片最大 {MAX_UPLOAD_MB}MB")

    st.header("📝 填写内容")
    name = st.text_input(name_label, name_default, max_chars=10, help="最多10个字")
    phone = st.text_input("联系电话", "138-xxxx-xxxx", max_chars=20, help="最多20个字")
    features = st.text_area(features_label, features_default, max_chars=200, help="最多200个字")
    lost_label = "丢失详情" if is_lost_mode else "走失详情"
    lost_default = "2026年1月20日，于XX小区北门附近丢失。" if is_lost_mode else "2026年1月20日，于XX小区北门附近走失。"
    lost_info = st.text_area(lost_label, lost_default, max_chars=200, help="最多200个字")
    reward = st.text_input("奖励金额 (选填)", "", max_chars=20, help="最多20个字")

    preview_clicked = st.button("🎨 预览海报", width="stretch")
    st.markdown(
        """
        <script>
          (function() {
            if (window.__previewCollapseInit) { return; }
            window.__previewCollapseInit = true;
            const collapseSidebar = () => {
              const selectors = [
                'button[data-testid="stSidebarCollapse"]',
                '[data-testid="collapsedControl"] button',
                'button[data-testid="stSidebarExpand"]',
                '[data-testid="stSidebarExpand"]',
                'button[kind="headerNoContext"]'
              ];
              for (const selector of selectors) {
                const el = document.querySelector(selector);
                if (el && el.offsetParent !== null) { el.click(); return true; }
              }
              const sidebar = document.querySelector('section[data-testid="stSidebar"]');
              if (sidebar) {
                sidebar.setAttribute("aria-expanded", "false");
                sidebar.style.transform = "translateX(-100%)";
              }
              return false;
            };
            const bind = () => {
              const btns = document.querySelectorAll("button");
              for (const btn of btns) {
                if (btn.textContent && btn.textContent.includes("预览海报")) {
                  if (!btn.dataset.previewCollapseBound) {
                    btn.dataset.previewCollapseBound = "1";
                    btn.addEventListener("click", () => {
                      if (window.innerWidth <= 768) {
                        setTimeout(collapseSidebar, 50);
                      }
                    });
                  }
                  return true;
                }
              }
              return false;
            };
            if (!bind()) {
              const observer = new MutationObserver(() => {
                if (bind()) { observer.disconnect(); }
              });
              observer.observe(document.body, { childList: true, subtree: true });
              setTimeout(() => observer.disconnect(), 5000);
            }
          })();
        </script>
        """,
        unsafe_allow_html=True,
    )

pet_raw_bytes = validate_upload(pet_photo, "宠物主图", "pet_photo") or st.session_state.get("upload_bytes_pet_photo")
qr_raw_bytes = validate_upload(qr_code, "微信二维码", "qr_code") or st.session_state.get("upload_bytes_qr_code")
has_pet = bool(pet_photo) or bool(pet_raw_bytes)

bad_hits = {}
for label, value in {
    name_label: name,
    "联系电话": phone,
    features_label: features,
    "走失详情": lost_info,
    "奖励金额": reward,
}.items():
    hits = find_bad_words(value)
    if hits:
        bad_hits[label] = hits

if bad_hits:
    words = sorted({word for hits in bad_hits.values() for word in hits})
    st.error(f"内容包含违规词汇，请修改：{', '.join(words)}")
    st.stop()

if preview_clicked:
    if has_pet:
        st.session_state["preview_notice"] = True
    else:
        st.info("正在生成中，请稍后。")

if st.session_state["preview_notice"]:
    if has_pet:
        st.success("✅ 海报生成成功！请下滑查看预览并长按保存。")
        st.markdown("[⬇️ 跳到预览](#preview)")
        st.markdown("<script>window.location.hash='preview';</script>", unsafe_allow_html=True)
        st.session_state["preview_notice"] = False

if has_pet:
    st.markdown('<div id="preview"></div>', unsafe_allow_html=True)
    if preview_clicked:
        with st.spinner("正在为您排版生成海报..."):
            time.sleep(0.05)

    pet_source = pet_raw_bytes or (pet_photo.getvalue() if pet_photo else None)
    pet_bytes = compress_image_bytes(pet_source, max_width=conf["size"][0])
    if qr_raw_bytes:
        qr_bytes = compress_image_bytes(qr_raw_bytes, max_width=1000)
    else:
        qr_bytes = None
    poster_bytes = render_poster(
        scene_choice,
        main_color,
        poster_title,
        name_prefix,
        name,
        phone,
        features,
        lost_info,
        reward,
        pet_bytes,
        qr_bytes,
    )

    st.image(poster_bytes, use_container_width=True)
    st.markdown(
        """
        <div class="mobile-tip" style="background-color: #f0f7ff; border-left: 5px solid #2196f3; padding: 12px 14px; border-radius: 8px; margin: 10px 0;">
            <p style="color: #0d47a1; font-size: 0.9rem; margin: 0;">
                <b>📱 手机保存小技巧：</b><br>
                • <b>推荐：</b>直接<strong>长按上方海报</strong>，选择「存储到照片」。<br>
                • 或者点击下方「发送海报」通过系统分享保存。
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    btn_label = "下载 A4 打印版" if "打印" in scene_choice else "下载海报图片"
    left_btn, right_btn = st.columns(2)
    with left_btn:
        st.download_button(
            btn_label,
            data=poster_bytes,
            file_name="Lost_Pet_Poster.jpg",
            mime="image/jpeg",
            use_container_width=True,
        )
    with right_btn:
        poster_b64 = base64.b64encode(poster_bytes).decode("ascii")
        components.html(
            f"""
            <div style="width:100%;">
              <button id="shareBtn" style="width:100%;height:3em;border-radius:20px;border:0;background:#1E1E1E;color:#fff;font-size:0.95rem;cursor:pointer;">
                发送海报
              </button>
            </div>
            <script>
              const btn = document.getElementById("shareBtn");
              btn.addEventListener("click", async () => {{
                try {{
                  const dataUrl = "data:image/jpeg;base64,{poster_b64}";
                  const res = await fetch(dataUrl);
                  const blob = await res.blob();
                  const file = new File([blob], "Lost_Pet_Poster.jpg", {{ type: "image/jpeg" }});
                  if (navigator.canShare && navigator.canShare({{ files: [file] }})) {{
                    await navigator.share({{ files: [file], title: "寻宠启示生成器" }});
                  }} else if (navigator.share) {{
                    await navigator.share({{ title: "寻宠启示生成器", url: dataUrl }});
                  }} else {{
                    alert("无法打开系统分享，请长按上方图片保存。");
                  }}
                }} catch (e) {{
                  alert("无法打开系统分享，请长按上方图片保存。");
                }}
              }});
            </script>
            """,
            height=54,
        )
else:
    st.markdown(
        """
        <div class="landing-subtitle">
          寻宠 / 寻物海报生成器
        </div>
        <style>
          .landing-subtitle {
            text-align: center;
            margin: 12px 0 10px;
            color: #333;
            font-size: 1rem;
            width: 100%;
          }
        </style>
        """,
        unsafe_allow_html=True,
    )
    st.image(LOGO_URL, use_container_width=True)
    col_a, col_b, col_c = st.columns(3)
    with col_a:
        st.markdown('<div style="text-align:center;">⚡️ **一键排版**</div>', unsafe_allow_html=True)
    with col_b:
        st.markdown('<div style="text-align:center;">🖨️ **高清画质**</div>', unsafe_allow_html=True)
    with col_c:
        st.markdown('<div style="text-align:center;">📱 **双模式支持**</div>', unsafe_allow_html=True)
    st.markdown(
        """
        <div style="text-align:center; font-size:0.75rem; color:#888; margin:12px 0 4px; line-height:1.4;">
          ©️2026<br />juejiangfm@gmail.com
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown(
        """
        <div style="text-align:center; font-size:0.7rem; color:#999; margin:4px 0 0;">
          寻宠启事 · 找猫大法 · Lost Pet Generator
        </div>
        """,
        unsafe_allow_html=True,
    )
