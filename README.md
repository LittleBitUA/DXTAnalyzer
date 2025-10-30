# DDS Pixel Format Viewer (with PS3 swizzle) · Переглядач форматів DDS (з PS3 swizzle)

Невелика утиліта на **PyQt5** для перегляду заголовків **DDS** і швидкого визначення формату пікселів
(DXT1/3/5 — BC1/2/3, BC4/5/6H/7, RGBA8/BGRA8 тощо). Є експериментальні інструменти для **PS3 swizzle/unswizzle**
(Morton Z-порядок) для **RGBA8** та **BC1/BC2/BC3**.

A small **PyQt5** GUI utility to inspect **DDS** headers and show a friendly pixel format string
(DXT1/3/5 — BC1/2/3, BC4/5/6H/7, RGBA8/BGRA8, etc.). Includes experimental **PS3 swizzle/unswizzle**
(Morton Z-order) tools for **RGBA8** and **BC1/BC2/BC3**.

## Features / Можливості
- Bilingual UI (Українська / English) — переключається у **Налаштування → Мова** (зберігається через `QSettings`).
- DDS header parser: FourCC, DX10 (`DXGI_FORMAT`), маски, біти, розміри, кількість MIP-рівнів.
- Friendly format mapping: DXT1/3/5 (BC1/2/3), BC4/5/6H/7, RGBA8/BGRA8, X8R8G8B8 тощо.
- PS3 tools:
  - **Unsizzle → DDS** (raw→dds)
  - **Swizzle ← DDS** (dds→raw)
- Табличний вивід, копіювання результатів, експорт CSV.

## Limitations / Обмеження
- PS3 інструменти наразі обробляють лише **верхній MIP-рівень**.
- Swizzle/Unswizzle ґрунтується на **Morton Z-order** з паддінгом розмірів до степенів двійки
  (для RGBA8 — у пікселях, для BCn — у блоках 4×4).
- `Swizzle ← DDS`: payload-офсет обчислюється як **128 або 148 байт** (якщо є DX10-заголовок). DDS зі складною структурою/метаданими поки не підтримані.

## Install / Встановлення
```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
python -m pip install --upgrade pip
```

## Run / Запуск
```bash
python src/dds_pixel_format_viewer.py
# або: python src/dds_pixel_format_viewer.py path\to\file.dds
```

## PS3 Tools usage / Використання PS3-інструментів
- **Unsizzle → DDS (raw→dds):** оберіть RAW swizzled байти, задайте `Width/Height` та формат (`RGBA8`, `DXT1/3/5`), збережіть DDS.
- **Swizzle ← DDS (dds→raw):** оберіть DDS; отримаєте swizzled `.bin` з паддінгом (2ⁿ). Якщо у DDS є міпи, обробляється лише верхній.

> ℹ️ Якщо маєте конкретні дампи з PS3 — відкрийте issue з прикладом (формат, розміри, очікувана схема адресації), щоб точніше підлаштувати паддінги/порядок.

## Screenshots / Скріншоти
*(optional, додайте свої зображення до `docs/` і вставте тут)*

## Author / Автор
**«Little Bit»**

## License / Ліцензія
MIT (див. `LICENSE`).
