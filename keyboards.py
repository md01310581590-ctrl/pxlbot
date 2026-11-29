# -*- coding: utf-8 -*-
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from config import FOUNDER_USERNAME, CHANNEL_URL

def get_founder_url() -> str:
    username = FOUNDER_USERNAME or "Nicky_pxl"
    return f"https://t.me/{username.replace('@', '')}"

def get_channel_url() -> str:
    return CHANNEL_URL or "https://t.me/pxlbot_studios"

def get_main_menu_kb(is_admin: bool = False) -> InlineKeyboardMarkup:
    rows = [
        [
            InlineKeyboardButton(
                text="📋 Пройти опрос и забрать бонус",
                callback_data="start_survey",
                style="success"
            )
        ],
        [
            InlineKeyboardButton(
                text="🚀 Рассчитать смету проекта (1 мин)",
                callback_data="start_calc",
                style="primary"
            )
        ],
        [
            InlineKeyboardButton(
                text="💎 Тарифы и продукты под ключ",
                callback_data="services_menu"
            )
        ],
        [
            InlineKeyboardButton(
                text="🏛 Шоурум архитектуры и кейсы",
                callback_data="showroom_menu"
            )
        ],
        [
            InlineKeyboardButton(
                text="📅 Записаться на 20-мин аудит маржи",
                callback_data="start_audit_order"
            )
        ],
        [
            InlineKeyboardButton(
                text="📢 Наш Telegram-канал",
                url=get_channel_url()
            )
        ],
        [
            InlineKeyboardButton(
                text="👤 Связаться с руководителем студии",
                url=get_founder_url()
            )
        ]
    ]
    if is_admin:
        rows.append([
            InlineKeyboardButton(
                text="📊 Админ: Статистика и Excel",
                callback_data="admin_survey_panel",
                style="primary"
            )
        ])
    return InlineKeyboardMarkup(inline_keyboard=rows)

def get_bonus_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="📅 Записаться на 20-мин аудит маржи",
                    callback_data="start_audit_order",
                    style="success"
                )
            ],
            [
                InlineKeyboardButton(
                    text="🚀 Рассчитать смету мини-маркетплейса",
                    callback_data="start_calc",
                    style="primary"
                )
            ],
            [
                InlineKeyboardButton(
                    text="👤 Связаться с руководителем студии",
                    url=get_founder_url()
                )
            ],
            [
                InlineKeyboardButton(
                    text="🏠 Главное меню",
                    callback_data="to_main_menu"
                )
            ]
        ]
    )

def get_showroom_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="🛍 1. E-Commerce D2C: мини-маркетплейс в TG", callback_data="case_miniapp")],
            [InlineKeyboardButton(text="🚘 2. Автобизнес: запись и расчет ТО", callback_data="show_demo_auto")],
            [InlineKeyboardButton(text="⚖️ 3. LegalTech: ЮрБиржа с эскроу", callback_data="case_legal")],
            [InlineKeyboardButton(text="🌾 4. AgroTech: оптовый B2B-трейдинг", callback_data="case_agro")],
            [InlineKeyboardButton(text="🚀 Рассчитать проект под мою нишу", callback_data="start_calc", style="primary")],
            [InlineKeyboardButton(text="🏠 Главное меню", callback_data="to_main_menu")]
        ]
    )

def get_cases_kb() -> InlineKeyboardMarkup:
    return get_showroom_kb()

def get_single_case_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="⚡ Заказать похожее решение", callback_data="start_order", style="success")],
            [InlineKeyboardButton(text="🚀 Рассчитать смету", callback_data="start_calc", style="primary")],
            [InlineKeyboardButton(text="🏛 Все стенды шоурума", callback_data="showroom_menu")],
            [InlineKeyboardButton(text="🏠 Главное меню", callback_data="to_main_menu")]
        ]
    )

def get_services_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="🛍 D2C Мини-маркетплейс в TG (от 180 000 ₽)", callback_data="service_marketplace")],
            [InlineKeyboardButton(text="🌐 Омниканальная платформа Web+TG (от 480 000 ₽)", callback_data="service_omni")],
            [InlineKeyboardButton(text="📊 PxlData: парсинг и B2B аналитика (от 50 000 ₽)", callback_data="service_pxldata")],
            [InlineKeyboardButton(text="📅 Архитектурный экспресс-аудит (0 ₽ / 20 мин)", callback_data="start_audit_order", style="success")],
            [InlineKeyboardButton(text="🚀 Рассчитать смету в калькуляторе", callback_data="start_calc", style="primary")],
            [InlineKeyboardButton(text="🏠 Главное меню", callback_data="to_main_menu")]
        ]
    )

def get_single_service_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="⚡ Оставить заявку на этот продукт", callback_data="start_order", style="success")],
            [InlineKeyboardButton(text="🚀 Сконфигурировать в калькуляторе", callback_data="start_calc", style="primary")],
            [InlineKeyboardButton(text="💎 Все тарифы", callback_data="services_menu")],
            [InlineKeyboardButton(text="🏠 Главное меню", callback_data="to_main_menu")]
        ]
    )

def get_about_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="👤 Связаться с руководителем студии", url=get_founder_url(), style="success")],
            [InlineKeyboardButton(text="📢 Наш Telegram-канал", url=get_channel_url())],
            [InlineKeyboardButton(text="🚀 Рассчитать смету", callback_data="start_calc", style="primary")],
            [InlineKeyboardButton(text="🏠 Главное меню", callback_data="to_main_menu")]
        ]
    )

# --- Калькулятор ---

def get_calc_product_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="🛍 D2C Мини-маркетплейс в TG (180 000 ₽)", callback_data="calc_prod_marketplace")],
            [InlineKeyboardButton(text="🌐 Омниканал Web + TG (480 000 ₽)", callback_data="calc_prod_omni")],
            [InlineKeyboardButton(text="📊 PxlData: парсинг и аналитика (120 000 ₽)", callback_data="calc_prod_pxldata")],
            [InlineKeyboardButton(text="📅 Архитектурный аудит и схема (0 ₽)", callback_data="calc_prod_audit")],
            [InlineKeyboardButton(text="❌ Отмена", callback_data="to_main_menu")]
        ]
    )

def get_calc_integration_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="📦 МойСклад (остатки, заказы) [+35 000 ₽]", callback_data="calc_int_moysklad")],
            [InlineKeyboardButton(text="🏢 1С:Предприятие / УТ [+55 000 ₽]", callback_data="calc_int_1c")],
            [InlineKeyboardButton(text="📑 Google Sheets / Excel [+15 000 ₽]", callback_data="calc_int_sheets")],
            [InlineKeyboardButton(text="⚡ Без внешней учетной системы [0 ₽]", callback_data="calc_int_none")],
            [InlineKeyboardButton(text="⬅️ Назад к продуктам", callback_data="start_calc")]
        ]
    )

def get_calc_payment_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="💳 СБП 0.4% QR + Карты [+20 000 ₽]", callback_data="calc_pay_sbp")],
            [InlineKeyboardButton(text="🚚 СДЭК / Boxberry доставка [+30 000 ₽]", callback_data="calc_pay_delivery")],
            [InlineKeyboardButton(text="🔥 СБП + Карты + Доставка под ключ [+45 000 ₽]", callback_data="calc_pay_full")],
            [InlineKeyboardButton(text="🤝 Ручная обработка менеджером [0 ₽]", callback_data="calc_pay_none")],
            [InlineKeyboardButton(text="❌ Отмена", callback_data="to_main_menu")]
        ]
    )

def get_calc_addon_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="📲 QR-мост с упаковки товара [+25 000 ₽]", callback_data="calc_add_qr")],
            [InlineKeyboardButton(text="🎁 Программа лояльности [+40 000 ₽]", callback_data="calc_add_loyalty")],
            [InlineKeyboardButton(text="🎨 Индивидуальный UI/UX дизайн [+50 000 ₽]", callback_data="calc_add_design")],
            [InlineKeyboardButton(text="⚙️ Базовая комплектация [0 ₽]", callback_data="calc_add_none")],
            [InlineKeyboardButton(text="❌ Отмена", callback_data="to_main_menu")]
        ]
    )

def get_calc_result_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="✅ Зафиксировать смету и получить КП (Word)", callback_data="calc_submit_order", style="success")],
            [InlineKeyboardButton(text="🔄 Пересчитать заново", callback_data="start_calc")],
            [InlineKeyboardButton(text="👤 Связаться с руководителем студии", url=get_founder_url())],
            [InlineKeyboardButton(text="🏠 Главное меню", callback_data="to_main_menu")]
        ]
    )

def get_cancel_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="❌ Отмена в главное меню", callback_data="to_main_menu")]
        ]
    )

# --- CustDev Опрос за бонус ---

def get_survey_zones_kb(selected_indices: list[int], options: list[str]) -> InlineKeyboardMarkup:
    rows = []
    for idx, opt in enumerate(options):
        mark = "✅" if idx in selected_indices else "⬜"
        rows.append([
            InlineKeyboardButton(
                text=f"{mark} {opt}",
                callback_data=f"survey_zone_toggle_{idx}"
            )
        ])
    if selected_indices:
        rows.append([
            InlineKeyboardButton(
                text="Далее →",
                callback_data="survey_zone_next",
                style="success"
            )
        ])
    rows.append([InlineKeyboardButton(text="❌ Отмена в главное меню", callback_data="to_main_menu")])
    return InlineKeyboardMarkup(inline_keyboard=rows)

def get_survey_back_cancel_kb(back_cb: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="← Назад", callback_data=back_cb),
                InlineKeyboardButton(text="❌ Отмена", callback_data="to_main_menu")
            ]
        ]
    )

def get_survey_cost_kb(options: list[str]) -> InlineKeyboardMarkup:
    rows = [
        [InlineKeyboardButton(text=opt, callback_data=f"survey_cost_{idx}")]
        for idx, opt in enumerate(options)
    ]
    rows.append([
        InlineKeyboardButton(text="← Назад", callback_data="survey_back_to_problem"),
        InlineKeyboardButton(text="❌ Отмена", callback_data="to_main_menu")
    ])
    return InlineKeyboardMarkup(inline_keyboard=rows)

def get_survey_tried_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="⏭ Пропустить этот шаг →", callback_data="survey_skip_tried", style="primary")],
            [
                InlineKeyboardButton(text="← Назад", callback_data="survey_back_to_cost"),
                InlineKeyboardButton(text="❌ Отмена", callback_data="to_main_menu")
            ]
        ]
    )

def get_survey_revenue_kb(options: list[str]) -> InlineKeyboardMarkup:
    rows = [
        [InlineKeyboardButton(text=opt, callback_data=f"survey_rev_{idx}")]
        for idx, opt in enumerate(options)
    ]
    rows.append([
        InlineKeyboardButton(text="← Назад", callback_data="survey_back_to_tried"),
        InlineKeyboardButton(text="❌ Отмена", callback_data="to_main_menu")
    ])
    return InlineKeyboardMarkup(inline_keyboard=rows)

def get_survey_call_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="✅ Да, готов созвониться на 15 мин", callback_data="survey_call_yes", style="success")],
            [InlineKeyboardButton(text="⏳ Пока нужен только бонус", callback_data="survey_call_no")],
            [
                InlineKeyboardButton(text="← Назад", callback_data="survey_back_to_rev"),
                InlineKeyboardButton(text="❌ Отмена", callback_data="to_main_menu")
            ]
        ]
    )

def get_survey_contact_kb(username: str | None = None) -> InlineKeyboardMarkup:
    rows = []
    if username:
        clean = username.replace("@", "")
        rows.append([
            InlineKeyboardButton(
                text=f"📱 Использовать мой @{clean}",
                callback_data="survey_use_tg_username",
                style="success"
            )
        ])
    rows.append([
        InlineKeyboardButton(text="← Назад", callback_data="survey_back_to_call"),
        InlineKeyboardButton(text="❌ Отмена", callback_data="to_main_menu")
    ])
    return InlineKeyboardMarkup(inline_keyboard=rows)

# --- Админ-панель опроса ---

def get_admin_panel_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="📥 Скачать единый Excel (Ответы + Статистика)",
                    callback_data="admin_export_excel",
                    style="success"
                )
            ],
            [
                InlineKeyboardButton(
                    text="🔄 Обновить статистику",
                    callback_data="admin_survey_panel"
                )
            ],
            [
                InlineKeyboardButton(
                    text="🏠 Главное меню",
                    callback_data="to_main_menu"
                )
            ]
        ]
    )
