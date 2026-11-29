# -*- coding: utf-8 -*-
"""
Хранилище ответов CustDev-опроса (SQLite) + группировка статистики и экспорт в единый Excel (.xlsx).
"""
import os
import json
import sqlite3
import datetime
from collections import Counter
from typing import List, Dict, Any

import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "survey_data.db")
EXPORT_DIR = os.path.join(BASE_DIR, "generated_exports")

PROCESS_ZONE_OPTIONS = [
    "Финансы, юнит-экономика и учет",
    "Склад, логистика, остатки и закупки",
    "Маркетинг, реклама, карточки и аналитика",
    "Клиентская база, повторные продажи и D2C",
    "Команда, менеджеры и контроль рутины",
    "Другое (опишу на следующем шаге)",
]

COST_IMPACT_OPTIONS = [
    "До 30 000 ₽ / мес",
    "30 000 – 100 000 ₽ / мес",
    "Более 100 000 ₽ / мес",
    "Сложно посчитать, но сильно тормозит рост",
]

REVENUE_TIER_OPTIONS = [
    "До 3 млн ₽",
    "3–15 млн ₽",
    "15–50 млн ₽",
    "50+ млн ₽",
]


def init_db() -> None:
    os.makedirs(EXPORT_DIR, exist_ok=True)
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS survey_responses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                created_at TEXT NOT NULL,
                user_id INTEGER NOT NULL,
                username TEXT,
                full_name TEXT,
                process_zones TEXT NOT NULL,
                problem_text TEXT NOT NULL,
                cost_impact TEXT NOT NULL,
                tried_tools TEXT,
                revenue_tier TEXT NOT NULL,
                call_consent INTEGER NOT NULL DEFAULT 0,
                contact TEXT NOT NULL,
                source TEXT NOT NULL DEFAULT 'bot'
            )
            """
        )
        conn.commit()


def save_survey_response(
    user_id: int,
    username: str,
    full_name: str,
    process_zones: List[str],
    problem_text: str,
    cost_impact: str,
    tried_tools: str,
    revenue_tier: str,
    call_consent: bool,
    contact: str,
    source: str = "bot",
) -> int:
    init_db()
    now_str = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    zones_json = json.dumps(process_zones, ensure_ascii=False)
    with sqlite3.connect(DB_PATH) as conn:
        cur = conn.execute(
            """
            INSERT INTO survey_responses (
                created_at, user_id, username, full_name,
                process_zones, problem_text, cost_impact, tried_tools,
                revenue_tier, call_consent, contact, source
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                now_str,
                user_id,
                username or "",
                full_name or "",
                zones_json,
                problem_text.strip(),
                cost_impact.strip(),
                (tried_tools or "").strip(),
                revenue_tier.strip(),
                1 if call_consent else 0,
                contact.strip(),
                source,
            ),
        )
        conn.commit()
        return cur.lastrowid


def get_all_responses() -> List[Dict[str, Any]]:
    init_db()
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        rows = conn.execute(
            "SELECT * FROM survey_responses ORDER BY id DESC"
        ).fetchall()
    result: List[Dict[str, Any]] = []
    for row in rows:
        item = dict(row)
        try:
            item["process_zones_list"] = json.loads(item["process_zones"])
        except Exception:
            item["process_zones_list"] = [item["process_zones"]] if item["process_zones"] else []
        result.append(item)
    return result


def get_survey_stats() -> Dict[str, Any]:
    rows = get_all_responses()
    total = len(rows)
    zone_counts: Counter = Counter()
    cost_counts: Counter = Counter()
    rev_counts: Counter = Counter()
    call_yes = 0

    for r in rows:
        for z in r["process_zones_list"]:
            zone_counts[z] += 1
        cost_counts[r["cost_impact"]] += 1
        rev_counts[r["revenue_tier"]] += 1
        if r["call_consent"]:
            call_yes += 1

    return {
        "total": total,
        "call_yes": call_yes,
        "call_no": total - call_yes,
        "call_pct": round((call_yes / total) * 100, 1) if total else 0.0,
        "zones": zone_counts,
        "costs": cost_counts,
        "revenues": rev_counts,
        "rows": rows,
    }


def _style_header_row(ws, row_idx: int, col_count: int, fill_hex: str = "1E3A8A") -> None:
    fill = PatternFill("solid", fgColor=fill_hex)
    font = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
    align = Alignment(horizontal="center", vertical="center", wrap_text=True)
    thin = Side(border_style="thin", color="CBD5E1")
    border = Border(left=thin, right=thin, top=thin, bottom=thin)

    ws.row_dimensions[row_idx].height = 28
    for c in range(1, col_count + 1):
        cell = ws.cell(row=row_idx, column=c)
        cell.fill = fill
        cell.font = font
        cell.alignment = align
        cell.border = border


def _style_data_cell(cell, wrap: bool = True, align_h: str = "left", bold: bool = False, fill_hex: str = None) -> None:
    thin = Side(border_style="thin", color="E2E8F0")
    cell.border = Border(left=thin, right=thin, top=thin, bottom=thin)
    cell.font = Font(name="Calibri", size=10, bold=bold, color="0F172A")
    cell.alignment = Alignment(horizontal=align_h, vertical="top", wrap_text=wrap)
    if fill_hex:
        cell.fill = PatternFill("solid", fgColor=fill_hex)


def export_survey_excel() -> str:
    """
    Генерирует единый Excel (.xlsx) файл с 3 листами:
    1. Все респонденты
    2. Сводка и статистика
    3. Группировка по зонам
    """
    stats = get_survey_stats()
    rows = stats["rows"]
    total = stats["total"]

    wb = openpyxl.Workbook()

    # ─── ЛИСТ 1: Все респонденты ───
    ws1 = wb.active
    ws1.title = "Все респонденты"
    ws1.views.sheetView[0].showGridLines = True

    headers_1 = [
        "№",
        "Дата и время",
        "Имя (Telegram)",
        "Username",
        "Контакт для связи",
        "Оборот бизнеса",
        "Зоны проблем",
        "Описание задачи / боли",
        "Оценка потерь",
        "Что уже пробовали",
        "Готов на созвон",
        "Telegram ID",
    ]
    ws1.append(headers_1)
    _style_header_row(ws1, 1, len(headers_1), fill_hex="0F172A")
    ws1.freeze_panes = "A2"

    for idx, r in enumerate(rows, start=1):
        zones_str = "; ".join(r["process_zones_list"])
        tg_user = f"@{r['username']}" if r["username"] else "—"
        call_str = "Да" if r["call_consent"] else "Нет"
        row_vals = [
            r["id"],
            r["created_at"],
            r["full_name"] or "—",
            tg_user,
            r["contact"],
            r["revenue_tier"],
            zones_str,
            r["problem_text"],
            r["cost_impact"],
            r["tried_tools"] or "—",
            call_str,
            r["user_id"],
        ]
        ws1.append(row_vals)
        row_num = idx + 1
        bg = "F8FAFC" if idx % 2 == 0 else None
        for col_i in range(1, len(headers_1) + 1):
            align_h = "center" if col_i in (1, 2, 6, 11, 12) else "left"
            _style_data_cell(ws1.cell(row=row_num, column=col_i), wrap=True, align_h=align_h, fill_hex=bg)
            if col_i == 11:
                c = ws1.cell(row=row_num, column=col_i)
                if r["call_consent"]:
                    c.fill = PatternFill("solid", fgColor="DCFCE7")
                    c.font = Font(name="Calibri", size=10, bold=True, color="166534")
                else:
                    c.fill = PatternFill("solid", fgColor="F1F5F9")
                    c.font = Font(name="Calibri", size=10, color="475569")

    if rows:
        ws1.auto_filter.ref = f"A1:{get_column_letter(len(headers_1))}{len(rows) + 1}"

    widths_1 = [6, 19, 22, 18, 24, 16, 36, 48, 26, 32, 16, 14]
    for i, w in enumerate(widths_1, start=1):
        ws1.column_dimensions[get_column_letter(i)].width = w

    # ─── ЛИСТ 2: Сводка и статистика ───
    ws2 = wb.create_sheet("Сводка и статистика")
    ws2["A1"] = "СВОДНАЯ СТАТИСТИКА CUSTDEV-ОПРОСА PXL STUDIO"
    ws2["A1"].font = Font(name="Calibri", size=14, bold=True, color="0F172A")
    ws2["A2"] = f"Сформировано: {datetime.datetime.now().strftime('%d.%m.%Y %H:%M')}"
    ws2["A2"].font = Font(name="Calibri", size=10, italic=True, color="64748B")

    # KPI-блок
    ws2.cell(row=4, column=1, value="Ключевой показатель")
    ws2.cell(row=4, column=2, value="Значение")
    ws2.cell(row=4, column=3, value="Доля")
    _style_header_row(ws2, 4, 3, fill_hex="1D4ED8")

    kpi_rows = [
        ("Всего респондентов", total, "100%" if total else "0%"),
        ("Готовы созвониться на 15 мин", stats["call_yes"], f"{stats['call_pct']}%"),
        ("Только бонус (без созвона)", stats["call_no"], f"{round(100 - stats['call_pct'], 1) if total else 0}%"),
    ]
    for offset, (k, v, pct) in enumerate(kpi_rows, start=5):
        ws2.cell(row=offset, column=1, value=k)
        ws2.cell(row=offset, column=2, value=v)
        ws2.cell(row=offset, column=3, value=pct)
        _style_data_cell(ws2.cell(row=offset, column=1), bold=True)
        _style_data_cell(ws2.cell(row=offset, column=2), align_h="center", bold=True)
        _style_data_cell(ws2.cell(row=offset, column=3), align_h="center")

    def _write_stat_table(start_row: int, title: str, options: List[str], counter: Counter, denom: int) -> int:
        ws2.cell(row=start_row, column=1, value=title)
        ws2.cell(row=start_row, column=1).font = Font(name="Calibri", size=12, bold=True, color="0F172A")
        hdr_row = start_row + 1
        ws2.cell(row=hdr_row, column=1, value="Вариант ответа")
        ws2.cell(row=hdr_row, column=2, value="Кол-во ответов")
        ws2.cell(row=hdr_row, column=3, value="% от респондентов")
        _style_header_row(ws2, hdr_row, 3, fill_hex="0F172A")

        all_keys = list(options)
        for k in counter.keys():
            if k not in all_keys:
                all_keys.append(k)

        cur_row = hdr_row + 1
        for opt in all_keys:
            cnt = counter.get(opt, 0)
            pct = round((cnt / denom) * 100, 1) if denom else 0.0
            ws2.cell(row=cur_row, column=1, value=opt)
            ws2.cell(row=cur_row, column=2, value=cnt)
            ws2.cell(row=cur_row, column=3, value=f"{pct}%")
            bg = "F8FAFC" if (cur_row - hdr_row) % 2 == 0 else None
            _style_data_cell(ws2.cell(row=cur_row, column=1), fill_hex=bg)
            _style_data_cell(ws2.cell(row=cur_row, column=2), align_h="center", bold=(cnt > 0), fill_hex=bg)
            _style_data_cell(ws2.cell(row=cur_row, column=3), align_h="center", fill_hex=bg)
            cur_row += 1
        return cur_row + 1

    next_r = 9
    next_r = _write_stat_table(
        next_r,
        "1. Зоны ручного труда, хаоса и потерь (возможен мультивыбор)",
        PROCESS_ZONE_OPTIONS,
        stats["zones"],
        total,
    )
    next_r = _write_stat_table(
        next_r,
        "2. Оценка стоимости проблемы в месяц",
        COST_IMPACT_OPTIONS,
        stats["costs"],
        total,
    )
    _write_stat_table(
        next_r,
        "3. Текущий оборот бизнеса в месяц",
        REVENUE_TIER_OPTIONS,
        stats["revenues"],
        total,
    )

    ws2.column_dimensions["A"].width = 48
    ws2.column_dimensions["B"].width = 18
    ws2.column_dimensions["C"].width = 22

    # ─── ЛИСТ 3: Группировка по зонам ───
    ws3 = wb.create_sheet("Группировка по зонам")
    headers_3 = [
        "Проблемная зона",
        "№ анкеты",
        "Оборот бизнеса",
        "Оценка потерь",
        "Описание задачи / боли",
        "Что пробовали",
        "Контакт",
        "Созвон",
    ]
    ws3.append(headers_3)
    _style_header_row(ws3, 1, len(headers_3), fill_hex="065F46")
    ws3.freeze_panes = "A2"

    grouped_rows = []
    all_zones_order = list(PROCESS_ZONE_OPTIONS)
    for r in rows:
        for z in r["process_zones_list"]:
            if z not in all_zones_order:
                all_zones_order.append(z)

    for z in all_zones_order:
        for r in rows:
            if z in r["process_zones_list"]:
                grouped_rows.append((z, r))

    for idx, (z, r) in enumerate(grouped_rows, start=1):
        ws3.append([
            z,
            r["id"],
            r["revenue_tier"],
            r["cost_impact"],
            r["problem_text"],
            r["tried_tools"] or "—",
            r["contact"],
            "Да" if r["call_consent"] else "Нет",
        ])
        row_num = idx + 1
        bg = "F8FAFC" if idx % 2 == 0 else None
        for col_i in range(1, len(headers_3) + 1):
            align_h = "center" if col_i in (2, 3, 8) else "left"
            _style_data_cell(ws3.cell(row=row_num, column=col_i), wrap=True, align_h=align_h, fill_hex=bg, bold=(col_i == 1))

    if grouped_rows:
        ws3.auto_filter.ref = f"A1:{get_column_letter(len(headers_3))}{len(grouped_rows) + 1}"

    widths_3 = [38, 10, 16, 26, 48, 30, 24, 10]
    for i, w in enumerate(widths_3, start=1):
        ws3.column_dimensions[get_column_letter(i)].width = w

    os.makedirs(EXPORT_DIR, exist_ok=True)
    ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    out_path = os.path.join(EXPORT_DIR, f"PxlStudio_Survey_Report_{ts}.xlsx")
    wb.save(out_path)
    return out_path
