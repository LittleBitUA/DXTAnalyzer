# Українською

## Опис
Невелика утиліта на **PyQt5** для перегляду заголовків **DDS** і швидкого визначення формату пікселів (DXT1/3/5 — BC1/2/3, BC4/5/6H/7, RGBA8/BGRA8 тощо). Є експериментальні інструменти для **PS3 swizzle/unswizzle** (Morton Z-порядок) для **RGBA8** та **BC1/BC2/BC3**.

## Можливості
- Двомовний інтерфейс (Українська / English) — перемикається у **Налаштування → Мова** (зберігається через `QSettings`).
- Розбір заголовка DDS: FourCC, DX10 (`DXGI_FORMAT`), маски, бітність, розміри, кількість MIP-рівнів.
- «Дружні» назви форматів: DXT1/3/5 (BC1/2/3), BC4/5/6H/7, RGBA8/BGRA8, X8R8G8B8 тощо.
- PS3-інструменти:
  - **Unsizzle → DDS** (raw→dds)
  - **Swizzle ← DDS** (dds→raw)
- Табличний вивід, копіювання результатів, експорт CSV.

## Обмеження
- PS3 інструменти наразі обробляють лише **верхній MIP-рівень**.
- Swizzle/Unswizzle ґрунтується на **Morton Z-order** з паддінгом розмірів до степенів двійки (для RGBA8 — у пікселях, для BCn — у блоках 4×4).
- Для **Swizzle ← DDS** payload-офсет обчислюється як **128 або 148 байт** (якщо є DX10-заголовок). DDS зі складною структурою/метаданими поки не підтримані.

## Встановлення
```bash
python -m venv .venv
# Windows: .venv\Scriptsctivate
# Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
python -m pip install --upgrade pip
```

## Запуск
```bash
python src/dds_pixel_format_viewer.py
# або: python src/dds_pixel_format_viewer.py path	oile.dds
```

## Використання PS3-інструментів
- **Unsizzle → DDS (raw→dds):** оберіть RAW swizzled байти, задайте `Width/Height` та формат (`RGBA8`, `DXT1/3/5`), збережіть DDS.
- **Swizzle ← DDS (dds→raw):** оберіть DDS; отримаєте swizzled `.bin` з паддінгом (2ⁿ). Якщо у DDS є міпи, обробляється лише верхній.

> ℹ️ Маєте конкретні дампи з PS3? Відкрийте issue з прикладом (формат, розміри, очікувана схема адресації) — підженемо паддінги та порядок.

## Скріншоти
*(необов’язково; додайте свої зображення до `docs/` і вставте тут)*

## Автор
**«Little Bit»**

---

# In English

## Overview
A small **PyQt5** GUI utility to inspect **DDS** headers and show a friendly pixel format string (DXT1/3/5 — BC1/2/3, BC4/5/6H/7, RGBA8/BGRA8, etc.). Includes experimental **PS3 swizzle/unswizzle** (Morton Z-order) tools for **RGBA8** and **BC1/BC2/BC3**.

## Features
- Bilingual UI (Ukrainian / English) — switch in **Settings → Language** (persisted via `QSettings`).
- DDS header parser: FourCC, DX10 (`DXGI_FORMAT`), channel masks, bit depth, dimensions, mip count.
- Friendly format mapping: DXT1/3/5 (BC1/2/3), BC4/5/6H/7, RGBA8/BGRA8, X8R8G8B8, etc.
- PS3 tools:
  - **Unsizzle → DDS** (raw→dds)
  - **Swizzle ← DDS** (dds→raw)
- Tabular output, copy results, CSV export.

## Limitations
- PS3 tools currently process **top mip only**.
- Swizzle/Unswizzle is based on **Morton Z-order** with power-of-two padding (pixels for RGBA8, 4×4 blocks for BCn).
- For **Swizzle ← DDS**, payload offset is **128 or 148 bytes** (if a DX10 header is present). Complex DDS metadata/layouts are not yet supported.

## Install
```bash
python -m venv .venv
# Windows: .venv\Scriptsctivate
# Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
python -m pip install --upgrade pip
```

## Run
```bash
python src/dds_pixel_format_viewer.py
# or: python src/dds_pixel_format_viewer.py path	oile.dds
```

## PS3 Tools usage
- **Unsizzle → DDS (raw→dds):** choose RAW swizzled bytes, set `Width/Height` and format (`RGBA8`, `DXT1/3/5`), save DDS.
- **Swizzle ← DDS (dds→raw):** choose a DDS; you’ll get a swizzled `.bin` with 2ⁿ padding. If the DDS has mipmaps, only the top level is processed.

> ℹ️ If you have concrete PS3 dumps, open an issue with a sample (format, sizes, expected addressing) so we can fine‑tune padding/order.

## Author
**Little Bit**