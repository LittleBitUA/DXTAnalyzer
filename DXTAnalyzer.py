#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
DDS Pixel Format Viewer — bilingual (Українська/English), with PS3 swizzle tools
-------------------------------------------------------------------------------
- Reads DDS headers and shows a friendly Pixel Format string.
- PS3 tools: Unsizzle (raw→dds) and Swizzle (dds→raw) for RGBA8 and BC1/BC2/BC3 (top mip).
- Settings: Language (Українська / English), About dialog.

Requirements:
    pip install PyQt5
"""
import sys, os, struct
from dataclasses import dataclass
from typing import Optional
from PyQt5 import QtCore, QtGui, QtWidgets

# ----------------------- Language resources -----------------------

LANG = {
    'uk': {
        'app_title': "Переглядач форматів DDS (з PS3 swizzle)",
        'toolbar_main': "Головна",
        'open_dds': "Відкрити DDS…",
        'copy_results': "Копіювати результати",
        'export_csv': "Експортувати CSV",
        'clear': "Очистити",
        'tools': "Інструменти",
        'ps3_unswz': "PS3 Unsizzle → DDS (raw→dds)",
        'ps3_swz': "PS3 Swizzle ← DDS (dds→raw)",
        'settings': "Налаштування",
        'language': "Мова",
        'lang_uk': "Українська",
        'lang_en': "English",
        'about': "Про програму",
        'about_text': "Невеликий переглядач заголовків DDS із PS3 swizzle/unswizzle.\nАвтор: «Little Bit».",
        'status_drop': "Перетягніть файли DDS сюди або скористайтесь меню.",
        'dlg_select_dds': "Виберіть файли DDS",
        'dlg_dds_filter': "Файли DDS (*.dds);;Усі файли (*)",
        'dlg_export_csv': "Експортувати до CSV",
        'csv_default': "dds_формати.csv",
        'csv_filter': "CSV файли (*.csv);;Усі файли (*)",
        'loaded_n': "Завантажено {n} файл(и).",
        'copied': "Результати скопійовано до буфера обміну.",
        'cleared': "Очищено.",
        'col_file': "Файл",
        'col_format': "Формат",
        'col_fourdx': "FourCC/DXGI",
        'col_detail': "Деталі (маски/прапорці)",
        'col_w': "Ширина",
        'col_h': "Висота",
        'col_mips': "MIP-рівні",
        'col_status': "Статус",
        'status_ok': "OK",
        'status_error': "ПОМИЛКА",
        'err_read_fail': "Не вдалося прочитати файл: {e}",
        'err_dds_parse': "Неможливо розібрати DDS: {e}",
        'warn_mips': "Поки що підтримується лише 1 MIP-рівень. Будуть оброблені тільки верхні дані.",
        'raw_pick': "Оберіть RAW swizzled (PS3)",
        'all_files': "Усі файли (*)",
        'ask_w': "Ширина (px):",
        'ask_h': "Висота (px):",
        'ask_fmt_title': "Формат",
        'ask_fmt_text': "Оберіть формат:",
        'fmt_rgba8': "RGBA8 (A8R8G8B8)",
        'fmt_dxt1': "DXT1 (BC1)",
        'fmt_dxt3': "DXT3 (BC2)",
        'fmt_dxt5': "DXT5 (BC3)",
        'save_dds': "Зберегти DDS",
        'dds_files': "DDS файли (*.dds);;Усі файли (*)",
        'done_saved': "Збережено: {path}",
        'save_raw': "Зберегти RAW swizzled",
        'bin_files': "BIN файли (*.bin);;Усі файли (*)",
    },
    'en': {
        'app_title': "DDS Pixel Format Viewer (with PS3 swizzle)",
        'toolbar_main': "Main",
        'open_dds': "Open DDS…",
        'copy_results': "Copy Results",
        'export_csv': "Export CSV",
        'clear': "Clear",
        'tools': "Tools",
        'ps3_unswz': "PS3 Unsizzle → DDS (raw→dds)",
        'ps3_swz': "PS3 Swizzle ← DDS (dds→raw)",
        'settings': "Settings",
        'language': "Language",
        'lang_uk': "Українська",
        'lang_en': "English",
        'about': "About",
        'about_text': "A small DDS header viewer with PS3 swizzle/unswizzle.\nAuthor: «Little Bit».",
        'status_drop': "Drag & drop DDS files here or use the menu.",
        'dlg_select_dds': "Select DDS files",
        'dlg_dds_filter': "DDS Files (*.dds);;All Files (*)",
        'dlg_export_csv': "Export CSV",
        'csv_default': "dds_formats.csv",
        'csv_filter': "CSV Files (*.csv);;All Files (*)",
        'loaded_n': "Loaded {n} file(s).",
        'copied': "Results copied to clipboard.",
        'cleared': "Cleared.",
        'col_file': "File",
        'col_format': "Format",
        'col_fourdx': "FourCC/DXGI",
        'col_detail': "Detail (masks/flags)",
        'col_w': "Width",
        'col_h': "Height",
        'col_mips': "Mipmaps",
        'col_status': "Status",
        'status_ok': "OK",
        'status_error': "ERROR",
        'err_read_fail': "Failed to read file: {e}",
        'err_dds_parse': "Unable to parse DDS: {e}",
        'warn_mips': "Only top mip is supported at the moment. Upper level will be processed.",
        'raw_pick': "Pick RAW swizzled (PS3)",
        'all_files': "All Files (*)",
        'ask_w': "Width (px):",
        'ask_h': "Height (px):",
        'ask_fmt_title': "Format",
        'ask_fmt_text': "Choose a format:",
        'fmt_rgba8': "RGBA8 (A8R8G8B8)",
        'fmt_dxt1': "DXT1 (BC1)",
        'fmt_dxt3': "DXT3 (BC2)",
        'fmt_dxt5': "DXT5 (BC3)",
        'save_dds': "Save DDS",
        'dds_files': "DDS Files (*.dds);;All Files (*)",
        'done_saved': "Saved: {path}",
        'save_raw': "Save RAW swizzled",
        'bin_files': "BIN Files (*.bin);;All Files (*)",
    }
}

# ------------------------- DDS parsing ---------------------------

DDS_MAGIC = b'DDS '

DDPF_ALPHAPIXELS = 0x00000001
DDPF_ALPHA       = 0x00000002
DDPF_FOURCC      = 0x00000004
DDPF_RGB         = 0x00000040
DDPF_YUV         = 0x00000200
DDPF_LUMINANCE   = 0x00020000

FOURCC_DXT1 = b'DXT1'
FOURCC_DXT3 = b'DXT3'
FOURCC_DXT5 = b'DXT5'
FOURCC_DX10 = b'DX10'
FOURCC_ATI1 = b'ATI1'
FOURCC_ATI2 = b'ATI2'
FOURCC_BC4U = b'BC4U'
FOURCC_BC4S = b'BC4S'
FOURCC_BC5U = b'BC5U'
FOURCC_BC5S = b'BC5S'

DXGI_FORMAT = {
    24: "R8G8B8A8_UNORM",
    25: "R8G8B8A8_UNORM_SRGB",
    71: "BC1_UNORM", 72: "BC1_UNORM_SRGB",
    74: "BC2_UNORM", 75: "BC2_UNORM_SRGB",
    77: "BC3_UNORM", 78: "BC3_UNORM_SRGB",
    80: "BC4_UNORM", 81: "BC4_SNORM",
    83: "BC5_UNORM", 84: "BC5_SNORM",
    95: "BC6H_UF16", 96: "BC6H_SF16",
    98: "BC7_UNORM", 99: "BC7_UNORM_SRGB",
    87: "B8G8R8A8_UNORM", 88: "B8G8R8X8_UNORM",
}

def dxgi_to_friendly(fmt_id: int) -> str:
    name = DXGI_FORMAT.get(fmt_id, f"DXGI_FORMAT_{fmt_id}")
    mapping = {
        "BC1_UNORM": "BC1 (DXT1)",
        "BC1_UNORM_SRGB": "BC1 (DXT1) sRGB",
        "BC2_UNORM": "BC2 (DXT3)",
        "BC2_UNORM_SRGB": "BC2 (DXT3) sRGB",
        "BC3_UNORM": "BC3 (DXT5)",
        "BC3_UNORM_SRGB": "BC3 (DXT5) sRGB",
        "BC4_UNORM": "BC4 (ATI1N)",
        "BC4_SNORM": "BC4 SNORM (ATI1N)",
        "BC5_UNORM": "BC5 (ATI2N)",
        "BC5_SNORM": "BC5 SNORM (ATI2N)",
        "BC6H_UF16": "BC6H (Unsigned float)",
        "BC6H_SF16": "BC6H (Signed float)",
        "BC7_UNORM": "BC7",
        "BC7_UNORM_SRGB": "BC7 sRGB",
        "R8G8B8A8_UNORM": "R8G8B8A8 (RGBA8)",
        "R8G8B8A8_UNORM_SRGB": "R8G8B8A8 (RGBA8) sRGB",
        "B8G8R8A8_UNORM": "B8G8R8A8 (BGRA8)",
        "B8G8R8X8_UNORM": "B8G8R8X8",
    }
    return mapping.get(name, name)

@dataclass
class DDSInfo:
    ok: bool
    error: Optional[str]
    width: Optional[int]=None
    height: Optional[int]=None
    mipmaps: Optional[int]=None
    fourcc: Optional[str]=None
    dxgi_format_id: Optional[int]=None
    pixel_format_flags: Optional[int]=None
    rgb_bitcount: Optional[int]=None
    r_mask: Optional[int]=None
    g_mask: Optional[int]=None
    b_mask: Optional[int]=None
    a_mask: Optional[int]=None
    friendly_format: Optional[str]=None

def _fourcc_to_str(fourcc_bytes: bytes) -> str:
    try:
        return fourcc_bytes.decode('ascii', errors='ignore')
    except Exception:
        return ''.join(chr(b) if 32 <= b <= 126 else '.' for b in fourcc_bytes)

def _friendly_from_masks(bitcount, r, g, b, a, pf_flags) -> Optional[str]:
    if (pf_flags & DDPF_RGB) != 0:
        if bitcount == 32:
            if (r, g, b, a) == (0x00FF0000, 0x0000FF00, 0x000000FF, 0xFF000000):
                return "A8R8G8B8 (RGBA8)"
            if (r, g, b, a) == (0x000000FF, 0x0000FF00, 0x00FF0000, 0xFF000000):
                return "A8B8G8R8 (BGRA8)"
            if (r, g, b) == (0x00FF0000, 0x0000FF00, 0x000000FF) and a == 0:
                return "X8R8G8B8 (RGBX8)"
            if (r, g, b) == (0x000000FF, 0x0000FF00, 0x00FF0000) and a == 0:
                return "X8B8G8R8 (BGRX8)"
        if bitcount == 24 and (r, g, b, a) == (0x00FF0000, 0x0000FF00, 0x000000FF, 0):
            return "R8G8B8 (RGB24)"
        if bitcount == 16:
            if (r, g, b, a) == (0xF800, 0x07E0, 0x001F, 0):
                return "R5G6B5"
            if (r, g, b, a) == (0x7C00, 0x03E0, 0x001F, 0x8000):
                return "A1R5G5B5"
            if (r, g, b, a) == (0x0F00, 0x00F0, 0x000F, 0xF000):
                return "A4R4G4B4"
    if (pf_flags & DDPF_LUMINANCE) != 0:
        if bitcount == 8:
            return "L8 (R8)"
        if bitcount == 16 and a != 0:
            return "A8L8"
    if (pf_flags & DDPF_ALPHA) != 0 and bitcount == 8:
        return "A8"
    return None

def parse_dds(path: str) -> DDSInfo:
    try:
        with open(path, 'rb') as f:
            magic = f.read(4)
            if magic != DDS_MAGIC:
                return DDSInfo(ok=False, error="Not a DDS file (missing 'DDS ' magic)")
            header = f.read(124)
            if len(header) != 124:
                return DDSInfo(ok=False, error=f"Truncated DDS header ({len(header)} bytes)")

            size, flags, height, width, pitch_or_lin, depth, mipmaps = struct.unpack_from('<I I I I I I I', header, 0)

            pf_off = 72
            pf_size, pf_flags, pf_fourcc, pf_rgb_bits, pf_r, pf_g, pf_b, pf_a = struct.unpack_from('<I I 4s I I I I I', header, pf_off)

            caps, caps2, caps3, caps4, reserved2 = struct.unpack_from('<I I I I I', header, 104)

            info = DDSInfo(
                ok=True, error=None,
                width=width, height=height,
                mipmaps=(mipmaps if mipmaps else 1),
                pixel_format_flags=pf_flags,
                fourcc=_fourcc_to_str(pf_fourcc),
                rgb_bitcount=pf_rgb_bits,
                r_mask=pf_r, g_mask=pf_g, b_mask=pf_b, a_mask=pf_a,
            )

            if (pf_flags & DDPF_FOURCC) != 0:
                if pf_fourcc == FOURCC_DXT1:
                    friendly = "DXT1 (BC1)"
                elif pf_fourcc == FOURCC_DXT3:
                    friendly = "DXT3 (BC2)"
                elif pf_fourcc == FOURCC_DXT5:
                    friendly = "DXT5 (BC3)"
                elif pf_fourcc in (FOURCC_ATI1, FOURCC_BC4U, FOURCC_BC4S):
                    friendly = "BC4 (ATI1N)"
                elif pf_fourcc in (FOURCC_ATI2, FOURCC_BC5U, FOURCC_BC5S):
                    friendly = "BC5 (ATI2N)"
                elif pf_fourcc == FOURCC_DX10:
                    dxt10 = f.read(20)
                    if len(dxt10) != 20:
                        return DDSInfo(ok=False, error="Truncated DX10 header")
                    dxgi_format, resource_dimension, misc_flag, array_size, misc_flag2 = struct.unpack('<I I I I I', dxt10)
                    info.dxgi_format_id = dxgi_format
                    friendly = dxgi_to_friendly(dxgi_format)
                else:
                    friendly = info.fourcc.strip() or "FOURCC"
            else:
                friendly = _friendly_from_masks(pf_rgb_bits, pf_r, pf_g, pf_b, pf_a, pf_flags)
                if not friendly:
                    bits = []
                    if (pf_flags & DDPF_RGB): bits.append("RGB")
                    if (pf_flags & DDPF_ALPHAPIXELS): bits.append("ALPHAPIXELS")
                    if (pf_flags & DDPF_ALPHA): bits.append("ALPHA")
                    if (pf_flags & DDPF_LUMINANCE): bits.append("LUMINANCE")
                    if (pf_flags & DDPF_YUV): bits.append("YUV")
                    friendly = f"Uncompressed ({'+'.join(bits) or 'UNKNOWN'} {pf_rgb_bits}-bit)"
            info.friendly_format = friendly
            return info
    except Exception as e:
        return DDSInfo(ok=False, error=str(e))

# ----------------- PS3 Morton Z swizzle helpers -----------------

def next_pow2(n: int) -> int:
    return 1 if n <= 1 else 1 << (n - 1).bit_length()

def _part1by1(n: int) -> int:
    n &= 0x0000FFFF
    n = (n | (n << 8)) & 0x00FF00FF
    n = (n | (n << 4)) & 0x0F0F0F0F
    n = (n | (n << 2)) & 0x33333333
    n = (n | (n << 1)) & 0x55555555
    return n

def morton2D(x: int, y: int) -> int:
    return (_part1by1(y) << 1) | _part1by1(x)

def blocks_wh(w: int, h: int) -> tuple:
    return ((w + 3)//4, (h + 3)//4)

def unswizzle_rgba32_ps3(swizzled: bytes, w: int, h: int) -> bytes:
    pw, ph = next_pow2(w), next_pow2(h)
    bpp = 4
    expected = pw * ph * bpp
    if len(swizzled) < expected:
        raise ValueError(f"Expected {expected} bytes (padded {pw}x{ph}), got {len(swizzled)}")
    out = bytearray(w * h * bpp)
    for y in range(h):
        for x in range(w):
            s = morton2D(x, y) * bpp
            d = (y * w + x) * bpp
            out[d:d+4] = swizzled[s:s+4]
    return bytes(out)

def swizzle_rgba32_ps3(linear: bytes, w: int, h: int) -> bytes:
    pw, ph = next_pow2(w), next_pow2(h)
    bpp = 4
    if len(linear) < w * h * bpp:
        raise ValueError("Linear data too small for RGBA8")
    out = bytearray(pw * ph * bpp)
    for y in range(h):
        for x in range(w):
            s = (y * w + x) * bpp
            d = morton2D(x, y) * bpp
            out[d:d+4] = linear[s:s+4]
    return bytes(out)

def unswizzle_bcn_ps3(swizzled: bytes, w: int, h: int, block_bytes: int) -> bytes:
    bw, bh = blocks_wh(w, h)
    pbw, pbh = next_pow2(bw), next_pow2(bh)
    expected = pbw * pbh * block_bytes
    if len(swizzled) < expected:
        raise ValueError(f"Expected {expected} bytes (padded blocks {pbw}x{pbh}), got {len(swizzled)}")
    out = bytearray(bw * bh * block_bytes)
    for by in range(bh):
        for bx in range(bw):
            s = morton2D(bx, by) * block_bytes
            d = (by * bw + bx) * block_bytes
            out[d:d+block_bytes] = swizzled[s:s+block_bytes]
    return bytes(out)

def swizzle_bcn_ps3(linear: bytes, w: int, h: int, block_bytes: int) -> bytes:
    bw, bh = blocks_wh(w, h)
    pbw, pbh = next_pow2(bw), next_pow2(bh)
    if len(linear) < bw * bh * block_bytes:
        raise ValueError("Linear data too small for BCn")
    out = bytearray(pbw * pbh * block_bytes)
    for by in range(bh):
        for bx in range(bw):
            s = (by * bw + bx) * block_bytes
            d = morton2D(bx, by) * block_bytes
            out[d:d+block_bytes] = linear[s:s+block_bytes]
    return bytes(out)

# ---------------- DDS writer helpers (simple) --------------------

def make_dds_header_rgba8(width: int, height: int) -> bytes:
    header = bytearray(128)
    header[0:4] = b'DDS '
    struct.pack_into('<I', header, 4, 124)
    flags = 0x00021007  # CAPS|HEIGHT|WIDTH|PIXELFORMAT|PITCH
    struct.pack_into('<I', header, 8, flags)
    struct.pack_into('<I', header, 12, height)
    struct.pack_into('<I', header, 16, width)
    struct.pack_into('<I', header, 20, width * 4)  # pitch
    struct.pack_into('<I', header, 24, 0)  # depth
    struct.pack_into('<I', header, 28, 1)  # mips

    pf_off = 4 + 72
    struct.pack_into('<I', header, pf_off + 0, 32)
    struct.pack_into('<I', header, pf_off + 4, DDPF_RGB | DDPF_ALPHAPIXELS)
    header[pf_off + 8: pf_off + 12] = b'\x00\x00\x00\x00'   # fourCC
    struct.pack_into('<I', header, pf_off + 12, 32)         # RGBBitCount
    struct.pack_into('<I', header, pf_off + 16, 0x00FF0000) # R
    struct.pack_into('<I', header, pf_off + 20, 0x0000FF00) # G
    struct.pack_into('<I', header, pf_off + 24, 0x000000FF) # B
    struct.pack_into('<I', header, pf_off + 28, 0xFF000000) # A

    caps_off = 4 + 104
    struct.pack_into('<I', header, caps_off + 0, 0x00001000)  # DDSCAPS_TEXTURE
    struct.pack_into('<I', header, caps_off + 4, 0)
    struct.pack_into('<I', header, caps_off + 8, 0)
    struct.pack_into('<I', header, caps_off +12, 0)
    struct.pack_into('<I', header, caps_off +16, 0)
    return bytes(header)

def make_dds_header_bc(width: int, height: int, fourcc: bytes) -> bytes:
    header = bytearray(128)
    header[0:4] = b'DDS '
    struct.pack_into('<I', header, 4, 124)
    flags = 0x0002100F  # CAPS|HEIGHT|WIDTH|PIXELFORMAT|LINEARSIZE
    struct.pack_into('<I', header, 8, flags)
    struct.pack_into('<I', header, 12, height)
    struct.pack_into('<I', header, 16, width)
    bw, bh = blocks_wh(width, height)
    block_bytes = 8 if fourcc == FOURCC_DXT1 else 16
    linear_size = bw * bh * block_bytes
    struct.pack_into('<I', header, 20, linear_size)
    struct.pack_into('<I', header, 24, 0)
    struct.pack_into('<I', header, 28, 1)

    pf_off = 4 + 72
    struct.pack_into('<I', header, pf_off + 0, 32)
    struct.pack_into('<I', header, pf_off + 4, DDPF_FOURCC)
    header[pf_off + 8: pf_off + 12] = fourcc
    struct.pack_into('<I', header, pf_off + 12, 0)
    struct.pack_into('<I', header, pf_off + 16, 0)
    struct.pack_into('<I', header, pf_off + 20, 0)
    struct.pack_into('<I', header, pf_off + 24, 0)
    struct.pack_into('<I', header, pf_off + 28, 0)

    caps_off = 4 + 104
    struct.pack_into('<I', header, caps_off + 0, 0x00001000)  # DDSCAPS_TEXTURE
    struct.pack_into('<I', header, caps_off + 4, 0)
    struct.pack_into('<I', header, caps_off + 8, 0)
    struct.pack_into('<I', header, caps_off +12, 0)
    struct.pack_into('<I', header, caps_off +16, 0)
    return bytes(header)

# ------------------------------ GUI ------------------------------

class DropTable(QtWidgets.QTableWidget):
    filesDropped = QtCore.pyqtSignal(list)
    def __init__(self, *a, **k):
        super().__init__(*a, **k); self.setAcceptDrops(True)
    def dragEnterEvent(self, e): 
        e.acceptProposedAction() if e.mimeData().hasUrls() else super().dragEnterEvent(e)
    def dragMoveEvent(self, e):
        e.acceptProposedAction() if e.mimeData().hasUrls() else super().dragMoveEvent(e)
    def dropEvent(self, e):
        paths = [u.toLocalFile() for u in e.mimeData().urls() if u.isLocalFile()]
        paths = [p for p in paths if p and os.path.isfile(p)]
        if paths: self.filesDropped.emit(paths)

class MainWindow(QtWidgets.QMainWindow):
    def __init__(self):
        super().__init__()
        self.settings = QtCore.QSettings("LittleBit", "DDSViewerPS3")
        self.current_lang = self.settings.value("lang", "uk")
        if self.current_lang not in LANG: self.current_lang = 'uk'

        # Core UI
        self.table = DropTable(0, 8, self)
        self.table.horizontalHeader().setStretchLastSection(True)
        self.table.setSelectionBehavior(QtWidgets.QAbstractItemView.SelectRows)
        self.table.setEditTriggers(QtWidgets.QAbstractItemView.NoEditTriggers)
        self.table.setAlternatingRowColors(True)
        self.table.filesDropped.connect(self.add_files)
        self.setCentralWidget(self.table)

        # Toolbars
        self.tb_main = self.addToolBar("main")
        self.tb_tools = self.addToolBar("tools")

        # Actions
        self.act_open = QtWidgets.QAction(self)
        self.act_open.triggered.connect(self.open_files)
        self.tb_main.addAction(self.act_open)

        self.act_copy = QtWidgets.QAction(self)
        self.act_copy.triggered.connect(self.copy_results)
        self.tb_main.addAction(self.act_copy)

        self.act_csv = QtWidgets.QAction(self)
        self.act_csv.triggered.connect(self.export_csv)
        self.tb_main.addAction(self.act_csv)

        self.act_clear = QtWidgets.QAction(self)
        self.act_clear.triggered.connect(self.clear_table)
        self.tb_main.addAction(self.act_clear)

        self.act_unswz = QtWidgets.QAction(self)
        self.act_unswz.triggered.connect(self.ps3_unswizzle_to_dds)
        self.tb_tools.addAction(self.act_unswz)

        self.act_swz = QtWidgets.QAction(self)
        self.act_swz.triggered.connect(self.ps3_swizzle_from_dds)
        self.tb_tools.addAction(self.act_swz)

        # Menu bar -> Settings / Language / About
        menubar = self.menuBar()
        self.menu_settings = menubar.addMenu("")  # will be set by apply_language
        self.menu_language = QtWidgets.QMenu(self)
        self.menu_about = QtWidgets.QAction(self)
        self.menu_about.triggered.connect(self.show_about)

        # Language actions with exclusive group
        self.lang_group = QtWidgets.QActionGroup(self)
        self.lang_uk = QtWidgets.QAction("Українська", self, checkable=True)
        self.lang_en = QtWidgets.QAction("English", self, checkable=True)
        self.lang_group.addAction(self.lang_uk)
        self.lang_group.addAction(self.lang_en)
        self.lang_uk.triggered.connect(lambda: self.set_language('uk'))
        self.lang_en.triggered.connect(lambda: self.set_language('en'))
        self.menu_language.addAction(self.lang_uk)
        self.menu_language.addAction(self.lang_en)

        # Initialize texts
        self.apply_language()

        if len(sys.argv) > 1:
            self.add_files([p for p in sys.argv[1:] if os.path.isfile(p)])

    # ---------- Language handling ----------
    def tr(self, key: str) -> str:
        return LANG[self.current_lang].get(key, key)

    def apply_language(self):
        self.setWindowTitle(self.tr('app_title'))
        self.tb_main.setWindowTitle(self.tr('toolbar_main'))
        self.tb_tools.setWindowTitle(self.tr('tools'))
        self.act_open.setText(self.tr('open_dds'))
        self.act_copy.setText(self.tr('copy_results'))
        self.act_csv.setText(self.tr('export_csv'))
        self.act_clear.setText(self.tr('clear'))
        self.act_unswz.setText(self.tr('ps3_unswz'))
        self.act_swz.setText(self.tr('ps3_swz'))

        # Menus
        self.menu_settings.setTitle(self.tr('settings'))
        self.menu_language.setTitle(self.tr('language'))
        self.menu_about.setText(self.tr('about'))
        # Rebuild settings menu
        self.menu_settings.clear()
        self.menu_settings.addMenu(self.menu_language)
        self.menu_settings.addAction(self.menu_about)

        # Language selection state
        self.lang_uk.setText(self.tr('lang_uk'))
        self.lang_en.setText(self.tr('lang_en'))
        if self.current_lang == 'uk':
            self.lang_uk.setChecked(True); self.lang_en.setChecked(False)
        else:
            self.lang_uk.setChecked(False); self.lang_en.setChecked(True)

        # Status tip
        self.statusBar().showMessage(self.tr('status_drop'))

        # Table headers
        headers = [
            self.tr('col_file'),
            self.tr('col_format'),
            self.tr('col_fourdx'),
            self.tr('col_detail'),
            self.tr('col_w'),
            self.tr('col_h'),
            self.tr('col_mips'),
            self.tr('col_status'),
        ]
        self.table.setColumnCount(8)
        self.table.setHorizontalHeaderLabels(headers)

        # Attach menus to menubar
        mb = self.menuBar()
        if self.menu_settings.menuAction() not in [a for a in mb.actions()]:
            mb.addMenu(self.menu_settings)

    def set_language(self, code: str):
        if code not in LANG: return
        self.current_lang = code
        self.settings.setValue("lang", code)
        self.apply_language()

    def show_about(self):
        QtWidgets.QMessageBox.information(self, self.tr('about'), self.tr('about_text'))

    # ---------- Core ops ----------
    def open_files(self):
        paths, _ = QtWidgets.QFileDialog.getOpenFileNames(self, self.tr('dlg_select_dds'), "", self.tr('dlg_dds_filter'))
        if paths: self.add_files(paths)

    def add_files(self, paths):
        for p in paths:
            info = parse_dds(p)
            r = self.table.rowCount(); self.table.insertRow(r)
            def set_item(c, text):
                it = QtWidgets.QTableWidgetItem(text)
                if c in (4,5,6): it.setTextAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignVCenter)
                self.table.setItem(r, c, it)
            set_item(0, os.path.basename(p))
            if info.ok:
                set_item(1, info.friendly_format or "")
                four_dx = ""
                if info.fourcc: four_dx = f"FourCC={info.fourcc}"
                if info.dxgi_format_id is not None:
                    four_dx = (four_dx+" | " if four_dx else "") + f"DXGI={info.dxgi_format_id} ({dxgi_to_friendly(info.dxgi_format_id)})"
                set_item(2, four_dx)
                det = []
                if info.rgb_bitcount is not None:
                    det.append(f"{info.rgb_bitcount}-bit")
                if info.r_mask is not None:
                    det.append(f"R={info.r_mask:08X} G={info.g_mask:08X} B={info.b_mask:08X} A={info.a_mask:08X}")
                if info.pixel_format_flags is not None:
                    fl = info.pixel_format_flags; bits=[]
                    if (fl & 0x40): bits.append("RGB")
                    if (fl & 0x01): bits.append("ALPHAPIXELS")
                    if (fl & 0x02): bits.append("ALPHA")
                    if (fl & 0x04): bits.append("FOURCC")
                    if (fl & 0x00020000): bits.append("LUMINANCE")
                    if (fl & 0x00000200): bits.append("YUV")
                    if bits: det.append("Flags=" + "+".join(bits))
                set_item(3, " | ".join(det))
                set_item(4, str(info.width or ""))
                set_item(5, str(info.height or ""))
                set_item(6, str(info.mipmaps or ""))
                set_item(7, self.tr('status_ok'))
            else:
                for c in range(1,7): set_item(c, "")
                set_item(7, f"{self.tr('status_error')}: {info.error or 'Unknown'}")
        self.table.resizeColumnsToContents()
        self.statusBar().showMessage(self.tr('loaded_n').format(n=self.table.rowCount()))

    def copy_results(self):
        lines = []
        for r in range(self.table.rowCount()):
            vals = [self.table.item(r,c).text() if self.table.item(r,c) else "" for c in range(self.table.columnCount())]
            file, fmt, fourdx, _, w, h, mips, status = vals
            lines.append(f"{file} — {fmt} [{w}x{h}, mips={mips}] ({fourdx}) — {status}")
        QtWidgets.QApplication.clipboard().setText("\n".join(lines))
        self.statusBar().showMessage(self.tr('copied'))

    def export_csv(self):
        path, _ = QtWidgets.QFileDialog.getSaveFileName(self, self.tr('dlg_export_csv'), self.tr('csv_default'), self.tr('csv_filter'))
        if not path: return
        import csv
        with open(path, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow([self.tr('col_file'), self.tr('col_format'), self.tr('col_fourdx'), self.tr('col_detail'),
                        self.tr('col_w'), self.tr('col_h'), self.tr('col_mips'), self.tr('col_status')])
            for r in range(self.table.rowCount()):
                w.writerow([self.table.item(r,c).text() if self.table.item(r,c) else "" for c in range(self.table.columnCount())])
        self.statusBar().showMessage(self.tr('done_saved').format(path=path))

    def clear_table(self):
        self.table.setRowCount(0); self.statusBar().showMessage(self.tr('cleared'))

    # ---------------- PS3 Tools -----------------
    def ps3_unswizzle_to_dds(self):
        in_path, _ = QtWidgets.QFileDialog.getOpenFileName(self, self.tr('raw_pick'), "", self.tr('all_files'))
        if not in_path: return
        try:
            raw = open(in_path, "rb").read()
        except Exception as e:
            QtWidgets.QMessageBox.critical(self, self.tr('status_error'), self.tr('err_read_fail').format(e=e))
            return
        # Ask geometry and format
        w, ok = QtWidgets.QInputDialog.getInt(self, self.tr('col_w'), self.tr('ask_w'), 256, 1, 16384, 1)
        if not ok: return
        h, ok = QtWidgets.QInputDialog.getInt(self, self.tr('col_h'), self.tr('ask_h'), 256, 1, 16384, 1)
        if not ok: return
        fmt_items = [self.tr('fmt_rgba8'), self.tr('fmt_dxt1'), self.tr('fmt_dxt3'), self.tr('fmt_dxt5')]
        fmt, ok = QtWidgets.QInputDialog.getItem(self, self.tr('ask_fmt_title'), self.tr('ask_fmt_text'), fmt_items, 0, False)
        if not ok: return

        # Decide format by checking substrings (works for both langs)
        try:
            if "RGBA8" in fmt:
                linear = unswizzle_rgba32_ps3(raw, w, h)
                header = make_dds_header_rgba8(w, h)
            elif "DXT1" in fmt or "BC1" in fmt:
                linear = unswizzle_bcn_ps3(raw, w, h, 8)
                header = make_dds_header_bc(w, h, FOURCC_DXT1)
            elif "DXT3" in fmt or "BC2" in fmt:
                linear = unswizzle_bcn_ps3(raw, w, h, 16)
                header = make_dds_header_bc(w, h, FOURCC_DXT3)
            elif "DXT5" in fmt or "BC3" in fmt:
                linear = unswizzle_bcn_ps3(raw, w, h, 16)
                header = make_dds_header_bc(w, h, FOURCC_DXT5)
            else:
                raise ValueError("Unsupported format choice")
        except Exception as e:
            QtWidgets.QMessageBox.critical(self, self.tr('status_error'), f"Unsizzle error: {e}")
            return

        out_path, _ = QtWidgets.QFileDialog.getSaveFileName(self, self.tr('save_dds'), os.path.splitext(in_path)[0] + "_unswizzled.dds", self.tr('dds_files'))
        if not out_path: return
        try:
            with open(out_path, "wb") as f:
                f.write(header)
                f.write(linear)
            QtWidgets.QMessageBox.information(self, "OK", self.tr('done_saved').format(path=out_path))
        except Exception as e:
            QtWidgets.QMessageBox.critical(self, self.tr('status_error'), self.tr('err_read_fail').format(e=e))

    def ps3_swizzle_from_dds(self):
        dds_path, _ = QtWidgets.QFileDialog.getOpenFileName(self, "DDS", "", self.tr('dds_files'))
        if not dds_path: return
        info = parse_dds(dds_path)
        if not info.ok:
            QtWidgets.QMessageBox.critical(self, self.tr('status_error'), self.tr('err_dds_parse').format(e=info.error))
            return
        if info.mipmaps and info.mipmaps != 1:
            QtWidgets.QMessageBox.warning(self, "Info", self.tr('warn_mips'))
        # read payload (no DX10 handling for payload offset here; basic 128 header assumed)
        try:
            with open(dds_path, "rb") as f:
                data = f.read()
        except Exception as e:
            QtWidgets.QMessageBox.critical(self, self.tr('status_error'), self.tr('err_read_fail').format(e=e))
            return
        header_size = 128 + (20 if (info.dxgi_format_id is not None or (info.fourcc == 'DX10')) else 0)
        payload = data[header_size:]
        w, h = info.width or 0, info.height or 0

        try:
            if info.pixel_format_flags & DDPF_FOURCC:
                if info.fourcc == "DXT1":
                    linear_len = ((w+3)//4)*((h+3)//4)*8
                    linear = payload[:linear_len]
                    swz = swizzle_bcn_ps3(linear, w, h, 8)
                elif info.fourcc == "DXT3":
                    linear_len = ((w+3)//4)*((h+3)//4)*16
                    linear = payload[:linear_len]
                    swz = swizzle_bcn_ps3(linear, w, h, 16)
                elif info.fourcc == "DXT5":
                    linear_len = ((w+3)//4)*((h+3)//4)*16
                    linear = payload[:linear_len]
                    swz = swizzle_bcn_ps3(linear, w, h, 16)
                else:
                    raise ValueError(f"Unsupported FOURCC for PS3 swizzle: {info.fourcc}")
            else:
                if info.rgb_bitcount == 32 and info.r_mask == 0x00FF0000 and info.g_mask == 0x0000FF00 and info.b_mask == 0x000000FF:
                    linear_len = w*h*4
                    linear = payload[:linear_len]
                    swz = swizzle_rgba32_ps3(linear, w, h)
                else:
                    raise ValueError("Only 32‑bit RGBA8 (A8R8G8B8) or BC1/BC2/BC3 supported")
        except Exception as e:
            QtWidgets.QMessageBox.critical(self, self.tr('status_error'), f"Swizzle error: {e}")
            return

        out_path, _ = QtWidgets.QFileDialog.getSaveFileName(self, self.tr('save_raw'), os.path.splitext(dds_path)[0] + "_ps3_swizzled.bin", self.tr('bin_files'))
        if not out_path: return
        try:
            with open(out_path, "wb") as f:
                f.write(swz)
            QtWidgets.QMessageBox.information(self, "OK", self.tr('done_saved').format(path=out_path))
        except Exception as e:
            QtWidgets.QMessageBox.critical(self, self.tr('status_error'), self.tr('err_read_fail').format(e=e))

def main():
    app = QtWidgets.QApplication(sys.argv)
    w = MainWindow(); w.show()
    sys.exit(app.exec_())

if __name__ == "__main__":
    main()
