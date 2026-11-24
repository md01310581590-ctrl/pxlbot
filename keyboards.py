# -*- coding: utf-8 -*-
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from config import FOUNDER_USERNAME, CHANNEL_URL

def get_founder_url() -> str:
    username = FOUNDER_USERNAME or "Nicky_px"
    return f"https://t.me/{username.replace('@', '')}"

def get_channel_url() -> str:
    return CHANNEL_URL or "https://t.me/pxlbot_studios"

def get_main_menu_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="Рассчитать смету проекта (1 мин)", callback_data="start_calc")
            ],
            [
                InlineKeyboardButton(text="Тарифы и продукты под ключ", callback_data="services_menu")
            ],
            [
                InlineKeyboardButton(text="Шоурум архитектуры и демо", callback_data="showroom_menu"),
                InlineKeyboardButton(text="Записаться на 20-мин аудит", callback_data="start_audit_order")
            ],
            [
                InlineKeyboardButton(text="Наш Telegram-канал", url=get_channel_url()),
                InlineKeyboardButton(text="Связаться с основателем", url=get_founder_url())
            ]
        ]
    )

def get_bonus_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="Записаться на 20-минутный аудит маржи", callback_data="start_audit_order")
            ],
            [
                InlineKeyboardButton(text="Рассчитать стоимость мини-маркетплейса", callback_data="start_calc")
            ],
            [
                InlineKeyboardButton(text="Написать Никите (@Nicky_px)", url=get_founder_url()),
                InlineKeyboardButton(text="Главное меню", callback_data="to_main_menu")
            ]
        ]
    )

def get_showroom_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="1. E-Commerce D2C: мини-маркетплейс в Telegram", callback_data="case_miniapp")],
            [InlineKeyboardButton(text="2. Автобизнес: запись и расчет стоимости ТО", callback_data="show_demo_auto")],
            [InlineKeyboardButton(text="3. LegalTech: ЮрБиржа с безопасной сделкой", callback_data="case_legal")],
            [InlineKeyboardButton(text="4. AgroTech: оптовый B2B-трейдинг зерна", callback_data="case_agro")],
            [InlineKeyboardButton(text="Рассчитать проект под мою нишу", callback_data="start_calc")],
            [InlineKeyboardButton(text="Главное меню", callback_data="to_main_menu")]
        ]
    )

def get_cases_kb() -> InlineKeyboardMarkup:
    return get_showroom_kb()

def get_single_case_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="Заказать похожее решение", callback_data="start_order")],
            [InlineKeyboardButton(text="Рассчитать смету", callback_data="start_calc")],
            [InlineKeyboardButton(text="Все стенды шоурума", callback_data="showroom_menu")],
            [InlineKeyboardButton(text="Главное меню", callback_data="to_main_menu")]
        ]
    )

def get_services_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="D2C Мини-маркетплейс в TG (от 180 000 руб)", callback_data="service_marketplace")],
            [InlineKeyboardButton(text="Омниканальная платформа Web+TG (от 480 000 руб)", callback_data="service_omni")],
            [InlineKeyboardButton(text="PxlData: парсинг и B2B аналитика (от 50 000 руб)", callback_data="service_pxldata")],
            [InlineKeyboardButton(text="Архитектурный экспресс-аудит (0 руб / 20 мин)", callback_data="start_audit_order")],
            [InlineKeyboardButton(text="Рассчитать смету в калькуляторе", callback_data="start_calc")],
            [InlineKeyboardButton(text="Главное меню", callback_data="to_main_menu")]
        ]
    )

def get_single_service_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="Оставить заявку на этот продукт", callback_data="start_order")],
            [InlineKeyboardButton(text="Сконфигурировать в калькуляторе", callback_data="start_calc")],
            [InlineKeyboardButton(text="Все тарифы", callback_data="services_menu")],
            [InlineKeyboardButton(text="Главное меню", callback_data="to_main_menu")]
        ]
    )

def get_about_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="Написать основателю (@Nicky_px)", url=get_founder_url())],
            [InlineKeyboardButton(text="Наш Telegram-канал", url=get_channel_url())],
            [InlineKeyboardButton(text="Рассчитать смету", callback_data="start_calc")],
            [InlineKeyboardButton(text="Главное меню", callback_data="to_main_menu")]
        ]
    )

# --- Калькулятор ---

def get_calc_product_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="D2C Мини-маркетплейс в TG (от 180 000 руб)", callback_data="calc_prod_marketplace")],
            [InlineKeyboardButton(text="Омниканальная экосистема Web + TG (от 480 000 руб)", callback_data="calc_prod_omni")],
            [InlineKeyboardButton(text="PxlData: парсинг и сбор аналитики (от 120 000 руб)", callback_data="calc_prod_pxldata")],
            [InlineKeyboardButton(text="Архитектурный аудит и схема (0 руб)", callback_data="calc_prod_audit")],
            [InlineKeyboardButton(text="Отмена", callback_data="to_main_menu")]
        ]
    )

def get_calc_integration_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="МойСклад (остатки, заказы, цены) [+35 000 руб]", callback_data="calc_int_moysklad")],
            [InlineKeyboardButton(text="1С:Предприятие / УТ [+55 000 руб]", callback_data="calc_int_1c")],
            [InlineKeyboardButton(text="Google Sheets / Excel [+15 000 руб]", callback_data="calc_int_sheets")],
            [InlineKeyboardButton(text="Без внешней учетной системы [0 руб]", callback_data="calc_int_none")],
            [InlineKeyboardButton(text="Назад к продуктам", callback_data="start_calc")]
        ]
    )

def get_calc_payment_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="СБП 0.4% QR + Банковские карты [+20 000 руб]", callback_data="calc_pay_sbp")],
            [InlineKeyboardButton(text="СДЭК / Boxberry расчет доставки [+30 000 руб]", callback_data="calc_pay_delivery")],
            [InlineKeyboardButton(text="СБП + Карты + Доставка под ключ [+45 000 руб]", callback_data="calc_pay_full")],
            [InlineKeyboardButton(text="Ручная обработка менеджером [0 руб]", callback_data="calc_pay_none")],
            [InlineKeyboardButton(text="Отмена", callback_data="to_main_menu")]
        ]
    )

def get_calc_addon_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="QR-мост с упаковки товара [+25 000 руб]", callback_data="calc_add_qr")],
            [InlineKeyboardButton(text="Сквозная программа лояльности [+40 000 руб]", callback_data="calc_add_loyalty")],
            [InlineKeyboardButton(text="Индивидуальный UI/UX дизайн [+50 000 руб]", callback_data="calc_add_design")],
            [InlineKeyboardButton(text="Базовая комплектация [0 руб]", callback_data="calc_add_none")],
            [InlineKeyboardButton(text="Отмена", callback_data="to_main_menu")]
        ]
    )

def get_calc_result_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="Зафиксировать смету и получить КП", callback_data="calc_submit_order")],
            [InlineKeyboardButton(text="Пересчитать заново", callback_data="start_calc")],
            [InlineKeyboardButton(text="Связаться с основателем", url=get_founder_url())],
            [InlineKeyboardButton(text="Главное меню", callback_data="to_main_menu")]
        ]
    )

def get_cancel_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="Отмена в главное меню", callback_data="to_main_menu")]
        ]
    )
