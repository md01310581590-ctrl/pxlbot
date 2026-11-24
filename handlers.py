# -*- coding: utf-8 -*-
import os
import logging
from aiogram import Router, F, Bot
from aiogram.types import Message, CallbackQuery
from aiogram.filters import CommandStart, CommandObject
from aiogram.fsm.context import FSMContext

from keyboards import (
    get_main_menu_kb,
    get_bonus_kb,
    get_showroom_kb,
    get_single_case_kb,
    get_services_kb,
    get_single_service_kb,
    get_about_kb,
    get_calc_product_kb,
    get_calc_integration_kb,
    get_calc_payment_kb,
    get_calc_addon_kb,
    get_calc_result_kb,
    get_cancel_kb,
    get_founder_url,
    get_channel_url
)
from states import CalculatorStates, OrderStates, AuditStates
from config import ADMIN_ID, FOUNDER_USERNAME

router = Router()
logger = logging.getLogger(__name__)

DYNAMIC_ADMIN_FILE = "admin_id.txt"

def get_admin_id() -> int:
    if ADMIN_ID and ADMIN_ID != 0:
        return ADMIN_ID
    if os.path.exists(DYNAMIC_ADMIN_FILE):
        try:
            with open(DYNAMIC_ADMIN_FILE, "r", encoding="utf-8") as f:
                return int(f.read().strip())
        except Exception:
            pass
    return 1850174341

def save_admin_id_if_founder(user) -> None:
    if not user:
        return
    username = (user.username or "").lower().replace("@", "")
    target = (FOUNDER_USERNAME or "nicky_pxl").lower().replace("@", "")
    if username == target or username == "nicky_px":
        try:
            with open(DYNAMIC_ADMIN_FILE, "w", encoding="utf-8") as f:
                f.write(str(user.id))
        except Exception:
            pass

async def safe_send_or_edit(call: CallbackQuery, text: str, reply_markup=None, parse_mode: str = "HTML"):
    try:
        if call.message and call.message.text:
            await call.message.edit_text(text=text, reply_markup=reply_markup, parse_mode=parse_mode)
        else:
            await call.message.answer(text=text, reply_markup=reply_markup, parse_mode=parse_mode)
    except Exception:
        await call.message.answer(text=text, reply_markup=reply_markup, parse_mode=parse_mode)

MAIN_WELCOME_TEXT = (
    "<b>PXL STUDIO // СУВЕРЕННЫЕ МИНИ-МАРКЕТПЛЕЙСЫ И D2C ПЛАТФОРМЫ</b>\n"
    "────────────────────────────────────\n\n"
    "Инженерная студия разработки собственных e-commerce платформ для брендов "
    "и селлеров маркетплейсов (Wildberries, Ozon).\n\n"
    "<b>Что мы создаем:</b>\n"
    "• Автономные мини-маркетплейсы в Telegram (Web Apps)\n"
    "• Омниканальные платформы (Web-витрина + Telegram + 1C/МойСклад)\n"
    "• QR-мосты с упаковки товара для перевода покупателей в собственную базу\n"
    "• Модули B2B Lead Intelligence и парсинга маркетплейсов (PxlData)\n\n"
    "<b>Ключевые преимущества:</b>\n"
    "• Возврат до 35% маржи, которую забирают комиссии площадок\n"
    "• Прием платежей через СБП с комиссией 0.4% вместо 25-30%\n"
    "• Полное юридическое отчуждение прав на исходный код (ст. 1285 ГК РФ)\n"
    "• Никаких конструкторов и ежемесячной аренды чужих движков\n\n"
    "Выберите интересующий раздел в меню ниже:"
)

BONUS_GUIDE_TEXT = (
    "<b>ВАШ БОНУС ОТ PXL STUDIO ГОТОВ К ИЗУЧЕНИЮ</b>\n"
    "────────────────────────────────────\n\n"
    "<b>РУКОВОДСТВО ДЛЯ СЕЛЛЕРА МАРКЕТПЛЕЙСОВ:</b>\n"
    "<i>«Как вернуть до 35% маржи и построить суверенный D2C канал без риска блокировок»</i>\n\n"
    "<b>1. Структура скрытых потерь на маркетплейсах:</b>\n"
    "• Базовая комиссия категории: 18 - 28%\n"
    "• Эквайринг площадки: 1.5 - 2.5%\n"
    "• Логистика и хранение (КВВ): 7 - 14%\n"
    "• Принудительное участие в акциях и автоснижение цен: до 15%\n"
    "Итог: селлер отдает от 28% до 42% выручки посреднику за каждого повторного покупателя.\n\n"
    "<b>2. Механика суверенного QR-моста:</b>\n"
    "• В упаковку каждого товара вкладывается брендированная карточка с полезным действием "
    "(расширенная гарантия, инструкция, подарок к следующему заказу).\n"
    "• Сканирование QR ведет в ваш собственный мини-маркетплейс в Telegram.\n"
    "• Покупатель авторизуется в 1 клик, а его контакт навсегда закрепляется в вашей CRM.\n\n"
    "<b>3. Экономика собственных повторных продаж:</b>\n"
    "• Комиссия СБП: всего 0.4% (экономия более 20-30% чистой маржи на каждом повторном чеке).\n"
    "• LTV покупателя остается в вашей компании, а не растворяется в каталоге конкурентов.\n\n"
    "<b>4. Чеклист 5 шагов запуска за 14 дней:</b>\n"
    "1. Определение пула высокомаржинальных SKU с частыми повторными заказами.\n"
    "2. Настройка выгрузки каталога и остатков из МойСклад / 1С / Таблицы.\n"
    "3. Развертывание Telegram Web App с быстрой корзиной и оплатой СБП.\n"
    "4. Печать первой партии вкладышей с уникальным QR-кодом.\n"
    "5. Запуск триггерных автоворонок дожима и начисления баллов за повторный заказ.\n\n"
    "────────────────────────────────────\n"
    "Хотите разобрать экономику вашего бренда с ведущим архитектором студии? "
    "Запишитесь на бесплатный 20-минутный экспресс-аудит:"
)

# ─── КОМАНДА /START ───

@router.message(CommandStart())
async def cmd_start(message: Message, command: CommandObject, state: FSMContext):
    await state.clear()
    save_admin_id_if_founder(message.from_user)

    user = message.from_user
    args = (command.args or "").strip().lower()

    if args in ["bonus", "survey_bonus", "survey"]:
        # Пользователь перешел с сайта за бонусом
        await message.answer(
            text=BONUS_GUIDE_TEXT,
            reply_markup=get_bonus_kb(),
            parse_mode="HTML"
        )

        admin_id = get_admin_id()
        if admin_id and message.bot:
            try:
                username_str = f"@{user.username}" if user.username else "без юзернейма"
                alert_text = (
                    "<b>НОВЫЙ ПОЛЬЗОВАТЕЛЬ ЗАБРАЛ БОНУС С САЙТА</b>\n"
                    "────────────────────────────\n"
                    f"<b>Имя:</b> {user.full_name}\n"
                    f"<b>Telegram:</b> {username_str}\n"
                    f"<b>User ID:</b> <code>{user.id}</code>\n"
                    f"<b>Источник:</b> CustDev опрос (сайт Pxl Studio)"
                )
                await message.bot.send_message(chat_id=admin_id, text=alert_text, parse_mode="HTML")
            except Exception as e:
                logger.error(f"Failed to alert admin about bonus claim: {e}")
        return

    # Стандартный старт
    await message.answer(
        text=MAIN_WELCOME_TEXT,
        reply_markup=get_main_menu_kb(),
        parse_mode="HTML"
    )

@router.callback_query(F.data == "to_main_menu")
async def cb_main_menu(call: CallbackQuery, state: FSMContext):
    await state.clear()
    await safe_send_or_edit(
        call,
        text=MAIN_WELCOME_TEXT,
        reply_markup=get_main_menu_kb(),
        parse_mode="HTML"
    )
    await call.answer()

# ─── ТАРИФЫ И ПРОДУКТЫ ───

@router.callback_query(F.data == "services_menu")
async def cb_services_menu(call: CallbackQuery):
    text = (
        "<b>ПРОДУКТОВАЯ ЛИНЕЙКА И ТАРИФЫ PXL STUDIO</b>\n"
        "────────────────────────────────────\n\n"
        "<b>1. D2C Мини-маркетплейс в Telegram (от 180 000 руб)</b>\n"
        "Полноценный интернет-магазин внутри мессенджера (Telegram Web App). "
        "Каталог с фильтрами, модификации, корзина, нативная оплата через СБП (0.4%) "
        "и автосинхронизация остатков с МойСклад / 1С.\n"
        "<i>Срок запуска: 14 - 21 день.</i>\n\n"
        "<b>2. Омниканальная экосистема Web + TG (от 480 000 руб)</b>\n"
        "Единая торговая платформа: быстрая web-витрина для поискового трафика + "
        "мобильное приложение в Telegram. Сквозная корзина, профиль покупателя, "
        "интеграция со СДЭК/Boxberry и отчуждение прав на исходный код (ст. 1285 ГК РФ).\n"
        "<i>Срок запуска: 30 - 45 дней.</i>\n\n"
        "<b>3. PxlData: парсинг и B2B аналитика (от 50 000 руб/мес или 120 000 руб под ключ)</b>\n"
        "Автоматический мониторинг цен конкурентов, остатков и позиций в категориях WB/Ozon. "
        "Сбор контактов ЛПР и поставщиков для B2B продаж.\n\n"
        "<b>4. Архитектурный экспресс-аудит (0 руб / 20 минут)</b>\n"
        "Анализ вашей юнит-экономики, расчет объема маржи, возвращаемой с комиссий маркетплейсов, "
        "и готовая блок-схема запуска платформы под ваш бизнес.\n\n"
        "Выберите тариф для подробного ознакомления:"
    )
    await safe_send_or_edit(call, text=text, reply_markup=get_services_kb(), parse_mode="HTML")
    await call.answer()

@router.callback_query(F.data == "service_marketplace")
async def cb_service_marketplace(call: CallbackQuery):
    text = (
        "<b>ТАРИФ: D2C МИНИ-МАРКЕТПЛЕЙС В TELEGRAM</b>\n"
        "────────────────────────────────────\n"
        "<b>Стоимость:</b> от 180 000 руб (фиксированная смета)\n"
        "<b>Срок реализации:</b> 14 - 21 рабочий день\n\n"
        "<b>Что входит в поставку:</b>\n"
        "• Telegram Web App витрина с премиальным мобильным UX\n"
        "• Каталог товаров с категориями, поиском и характеристиками\n"
        "• Корзина, оформление заказа в 2 касания без ввода паролей\n"
        "• Оплата СБП с мгновенным зачислением и комиссией 0.4%\n"
        "• Синхронизация каталога и остатков с МойСклад / 1С / Sheets\n"
        "• Уведомления покупателю о статусе доставки в чат Telegram\n"
        "• Панель администратора для управления заказами и клиентами\n"
        "• Передача исключительных прав на исходный код заказчику\n"
        "• Развертывание на защищенном сервере в РФ (152-ФЗ)"
    )
    await safe_send_or_edit(call, text=text, reply_markup=get_single_service_kb(), parse_mode="HTML")
    await call.answer()

@router.callback_query(F.data == "service_omni")
async def cb_service_omni(call: CallbackQuery):
    text = (
        "<b>ТАРИФ: ОМНИКАНАЛЬНАЯ ЭКОСИСТЕМА (WEB + TELEGRAM)</b>\n"
        "────────────────────────────────────\n"
        "<b>Стоимость:</b> от 480 000 руб\n"
        "<b>Срок реализации:</b> 30 - 45 рабочих дней\n\n"
        "<b>Что входит в поставку:</b>\n"
        "• Высокоскоростная Web-витрина для SEO-трафика и контекстной рекламы\n"
        "• Интегрированное Web App приложение в Telegram с общей корзиной\n"
        "• Единый клиентский профиль и баланс баллов программы лояльности\n"
        "• Двусторонняя синхронизация с 1С:УТ / МойСклад в реальном времени\n"
        "• Интеграция служб доставки: СДЭК, Boxberry, Почта России (калькулятор тарифов и трекинг)\n"
        "• Механика QR-моста для перевода покупателей с упаковки маркетплейсов\n"
        "• Триггерные цепочки повторных продаж при падении остатка у клиента\n"
        "• Полный юридический пакет: договор отчуждения прав (ст. 1285 ГК РФ) и NDA"
    )
    await safe_send_or_edit(call, text=text, reply_markup=get_single_service_kb(), parse_mode="HTML")
    await call.answer()

@router.callback_query(F.data == "service_pxldata")
async def cb_service_pxldata(call: CallbackQuery):
    text = (
        "<b>МОДУЛЬ: PXLDATA (ПАРСИНГ И B2B LEAD INTELLIGENCE)</b>\n"
        "────────────────────────────────────\n"
        "<b>Стоимость:</b> от 50 000 руб/мес или 120 000 руб под ключ\n"
        "<b>Срок внедрения:</b> 7 - 10 дней\n\n"
        "<b>Возможности системы:</b>\n"
        "• Непрерывный мониторинг цен, СПП и остатков конкурентов на WB и Ozon\n"
        "• Сбор базы селлеров с оборотом от 1 млн руб/мес с верификацией контактов\n"
        "• Выгрузка контактов ЛПР (генеральные директора, коммерческие отделы)\n"
        "• Telegram-оповещения об изменении цен конкурентов и out-of-stock\n"
        "• Экспорт данных в CRM (AmoCRM, Bitrix24, Excel, PostgreSQL)"
    )
    await safe_send_or_edit(call, text=text, reply_markup=get_single_service_kb(), parse_mode="HTML")
    await call.answer()

# ─── ШОУРУМ РЕШЕНИЙ ───

@router.callback_query(F.data == "showroom_menu")
async def cb_showroom_menu(call: CallbackQuery):
    text = (
        "<b>ШОУРУМ АРХИТЕКТУРНЫХ РЕШЕНИЙ PXL STUDIO</b>\n"
        "────────────────────────────────────\n\n"
        "Ознакомьтесь с реализованными проектами и архитектурными стендами студии:\n\n"
        "<b>1. E-Commerce D2C:</b> собственный мини-маркетплейс в Telegram с корзиной и СБП.\n"
        "<b>2. Автобизнес:</b> система записи, онлайн-калькулятор ТО и складской учет.\n"
        "<b>3. LegalTech:</b> платформа безопасных сделок с эскроу-логикой.\n"
        "<b>4. AgroTech:</b> B2B-трейдинг сельхозпродукции с биржевым стаканом цен.\n\n"
        "Выберите интересующий кейс для просмотра деталей:"
    )
    await safe_send_or_edit(call, text=text, reply_markup=get_showroom_kb(), parse_mode="HTML")
    await call.answer()

@router.callback_query(F.data == "case_miniapp")
async def cb_case_miniapp(call: CallbackQuery):
    text = (
        "<b>КЕЙС: E-COMMERCE D2C МИНИ-МАРКЕТПЛЕЙС</b>\n"
        "────────────────────────────────────\n"
        "<b>Задача:</b> Селлер одежды с оборотом 12 млн руб/мес на Wildberries терял "
        "до 32% на комиссиях площадки при высокой доле повторных покупок.\n\n"
        "<b>Решение:</b>\n"
        "• Развернут Telegram Web App каталог с удобной фильтрацией по размерам и цветам\n"
        "• В посылки добавлен вкладыш с QR-кодом на скидку 10% на повторный заказ через Telegram\n"
        "• Подключена оплата через СБП (комиссия 0.4%)\n"
        "• Настроена синхронизация остатков с МойСклад\n\n"
        "<b>Результат за 3 месяца:</b>\n"
        "• 2 840 постоянных клиентов переведены в суверенную базу студии\n"
        "• 24.2% заказов теперь оформляются напрямую без комиссий маркетплейса\n"
        "• Чистая сохраненная маржа: +680 000 руб ежемесячно"
    )
    await safe_send_or_edit(call, text=text, reply_markup=get_single_case_kb(), parse_mode="HTML")
    await call.answer()

@router.callback_query(F.data == "show_demo_auto")
async def cb_case_auto(call: CallbackQuery):
    text = (
        "<b>КЕЙС: АВТОБИЗНЕС И ДЕТЕЙЛИНГ</b>\n"
        "────────────────────────────────────\n"
        "<b>Задача:</b> Автоматизировать расчет сметы на ТО и детейлинг с учетом марки, "
        "модели и года выпуска авто, разгрузив мастеров-приемщиков.\n\n"
        "<b>Решение:</b>\n"
        "• Разработан интерактивный конфигуратор услуг с моментальным расчетом стоимости\n"
        "• Интеграция с базой запчастей и нормами времени\n"
        "• Автоматическая отправка коммерческого предложения в PDF\n"
        "• Бронирование слота на подъемник с напоминанием за 2 часа\n\n"
        "<b>Результат:</b> Время оформления заявки сократилось с 25 минут до 2 минут, "
        "конверсия из расчета в визит выросла на 38%."
    )
    await safe_send_or_edit(call, text=text, reply_markup=get_single_case_kb(), parse_mode="HTML")
    await call.answer()

@router.callback_query(F.data == "case_legal")
async def cb_case_legal(call: CallbackQuery):
    text = (
        "<b>КЕЙС: LEGALTECH «ЮРБИРЖА» (ESCROW & B2B)</b>\n"
        "────────────────────────────────────\n"
        "<b>Задача:</b> Создать безопасную среду для заказа юридических услуг с "
        "автоматическим депонированием средств и электронным актированием.\n\n"
        "<b>Решение:</b>\n"
        "• Telegram Web App с верификацией статуса адвокатов и юристов\n"
        "• Смарт-эскроу логика: заморозка средств до подписания акта выполненных работ\n"
        "• Автогенерация договоров и актов по шаблонам в соответствии с нормами ГК РФ\n"
        "• Полная конфиденциальность и шифрование данных клиентов"
    )
    await safe_send_or_edit(call, text=text, reply_markup=get_single_case_kb(), parse_mode="HTML")
    await call.answer()

@router.callback_query(F.data == "case_agro")
async def cb_case_agro(call: CallbackQuery):
    text = (
        "<b>КЕЙС: AGROTECH «АГРОТЕРМИНАЛ» (B2B ТРЕЙДИНГ)</b>\n"
        "────────────────────────────────────\n"
        "<b>Задача:</b> Автоматизировать оптовые закупки зерновых культур у сельхозпроизводителей "
        "с динамическим биржевым ценообразованием.\n\n"
        "<b>Решение:</b>\n"
        "• Бот-терминал с котировками культур по элеваторам и регионам\n"
        "• Автоматический расчет логистического плеча авто- и ж/д транспорта\n"
        "• Подача заявок на отгрузку и реестр сопроводительных документов (ФГИС «Зерно»)"
    )
    await safe_send_or_edit(call, text=text, reply_markup=get_single_case_kb(), parse_mode="HTML")
    await call.answer()

# ─── ИНТЕРАКТИВНЫЙ КАЛЬКУЛЯТОР СМЕТЫ ───

@router.callback_query(F.data == "start_calc")
async def cb_start_calc(call: CallbackQuery, state: FSMContext):
    await state.clear()
    await state.set_state(CalculatorStates.choosing_product)
    text = (
        "<b>ИНТЕРАКТИВНЫЙ КАЛЬКУЛЯТОР СМЕТЫ PXL STUDIO</b>\n"
        "────────────────────────────────────\n"
        "<b>Шаг 1 из 4:</b> Выберите базовый продукт проекта:\n\n"
        "• <b>D2C Мини-маркетплейс в Telegram</b> — витрина, корзина, СБП 0.4% (от 180 000 руб)\n"
        "• <b>Омниканальная экосистема Web + TG</b> — веб-сайт + TG Web App (от 480 000 руб)\n"
        "• <b>PxlData аналитика</b> — мониторинг конкурентов и парсинг (от 120 000 руб)\n"
        "• <b>Архитектурный аудит</b> — анализ маржи и схема архитектуры (0 руб)"
    )
    await safe_send_or_edit(call, text=text, reply_markup=get_calc_product_kb(), parse_mode="HTML")
    await call.answer()

@router.callback_query(CalculatorStates.choosing_product, F.data.startswith("calc_prod_"))
async def cb_calc_step1(call: CallbackQuery, state: FSMContext):
    prod_code = call.data.replace("calc_prod_", "")
    prices = {
        "marketplace": ("D2C Мини-маркетплейс в TG", 180000, "14-21 день"),
        "omni": ("Омниканальная платформа Web+TG", 480000, "30-45 дней"),
        "pxldata": ("PxlData модуль парсинга", 120000, "10-14 дней"),
        "audit": ("Архитектурный экспресс-аудит", 0, "1-2 дня")
    }
    prod_name, prod_price, prod_time = prices.get(prod_code, ("Мини-маркетплейс", 180000, "14-21 день"))
    await state.update_data(
        product_code=prod_code,
        product_name=prod_name,
        base_price=prod_price,
        timeline=prod_time
    )

    await state.set_state(CalculatorStates.choosing_integration)
    text = (
        f"Выбран продукт: <b>{prod_name}</b> ({prod_price:,} руб)\n\n"
        "<b>Шаг 2 из 4:</b> Выберите способ синхронизации остатков и склада:\n\n"
        "• <b>МойСклад</b> (+35 000 руб) — двусторонний обмен по REST API\n"
        "• <b>1С:Предприятие / УТ</b> (+55 000 руб) — интеграция с типовыми и кастомными конфигурациями\n"
        "• <b>Google Sheets / Excel</b> (+15 000 руб) — простое ведение каталога\n"
        "• <b>Без внешней синхронизации</b> (0 руб) — ручное управление через админку"
    )
    await safe_send_or_edit(call, text=text, reply_markup=get_calc_integration_kb(), parse_mode="HTML")
    await call.answer()

@router.callback_query(CalculatorStates.choosing_integration, F.data.startswith("calc_int_"))
async def cb_calc_step2(call: CallbackQuery, state: FSMContext):
    int_code = call.data.replace("calc_int_", "")
    integrations = {
        "moysklad": ("МойСклад (API)", 35000),
        "1c": ("1С:Предприятие / УТ", 55000),
        "sheets": ("Google Sheets / Excel", 15000),
        "none": ("Встроенная база студии", 0)
    }
    int_name, int_price = integrations.get(int_code, ("Встроенная база", 0))
    await state.update_data(
        integration_code=int_code,
        integration_name=int_name,
        integration_price=int_price
    )

    await state.set_state(CalculatorStates.choosing_payment)
    text = (
        f"Интеграция: <b>{int_name}</b> (+{int_price:,} руб)\n\n"
        "<b>Шаг 3 из 4:</b> Оплата и логистика заказов:\n\n"
        "• <b>СБП 0.4% QR + Банковские карты</b> (+20 000 руб)\n"
        "• <b>Расчет доставки СДЭК / Boxberry</b> (+30 000 руб)\n"
        "• <b>СБП + Карты + Доставка под ключ</b> (+45 000 руб)\n"
        "• <b>Ручная обработка менеджером</b> (0 руб)"
    )
    await safe_send_or_edit(call, text=text, reply_markup=get_calc_payment_kb(), parse_mode="HTML")
    await call.answer()

@router.callback_query(CalculatorStates.choosing_payment, F.data.startswith("calc_pay_"))
async def cb_calc_step3(call: CallbackQuery, state: FSMContext):
    pay_code = call.data.replace("calc_pay_", "")
    payments = {
        "sbp": ("СБП 0.4% + Карты", 20000),
        "delivery": ("СДЭК / Boxberry доставка", 30000),
        "full": ("СБП + Карты + Доставка под ключ", 45000),
        "none": ("Ручное подтверждение", 0)
    }
    pay_name, pay_price = payments.get(pay_code, ("Ручное подтверждение", 0))
    await state.update_data(
        payment_code=pay_code,
        payment_name=pay_name,
        payment_price=pay_price
    )

    await state.set_state(CalculatorStates.choosing_addon)
    text = (
        f"Оплата/логистика: <b>{pay_name}</b> (+{pay_price:,} руб)\n\n"
        "<b>Шаг 4 из 4:</b> Дополнительные модули масштабирования:\n\n"
        "• <b>QR-мост с упаковки товара</b> (+25 000 руб) — система вкладышей и трекинга переходов\n"
        "• <b>Программа лояльности</b> (+40 000 руб) — бонусные баллы, кэшбэк и уровни клиентов\n"
        "• <b>Индивидуальный UI/UX дизайн</b> (+50 000 руб) — авторский интерфейс под гайдлайн бренда\n"
        "• <b>Базовая комплектация</b> (0 руб)"
    )
    await safe_send_or_edit(call, text=text, reply_markup=get_calc_addon_kb(), parse_mode="HTML")
    await call.answer()

@router.callback_query(CalculatorStates.choosing_addon, F.data.startswith("calc_add_"))
async def cb_calc_step4(call: CallbackQuery, state: FSMContext):
    add_code = call.data.replace("calc_add_", "")
    addons = {
        "qr": ("QR-мост с упаковки", 25000),
        "loyalty": ("Сквозная программа лояльности", 40000),
        "design": ("Индивидуальный UI/UX дизайн", 50000),
        "none": ("Без доп. модулей", 0)
    }
    add_name, add_price = addons.get(add_code, ("Без доп. модулей", 0))
    
    data = await state.get_data()
    base_price = data.get("base_price", 180000)
    int_price = data.get("integration_price", 0)
    pay_price = data.get("payment_price", 0)

    total_price = base_price + int_price + pay_price + add_price
    await state.update_data(
        addon_code=add_code,
        addon_name=add_name,
        addon_price=add_price,
        total_price=total_price
    )

    prod_name = data.get("product_name", "D2C Мини-маркетплейс")
    int_name = data.get("integration_name", "Встроенная база")
    pay_name = data.get("payment_name", "Ручное подтверждение")
    timeline = data.get("timeline", "14-21 день")

    result_text = (
        "<b>ИТОГОВЫЙ РАСЧЕТ СМЕТЫ ПРОЕКТА</b>\n"
        "────────────────────────────────────\n"
        f"<b>Продукт:</b> {prod_name} ({base_price:,} руб)\n"
        f"<b>Склад/учет:</b> {int_name} (+{int_price:,} руб)\n"
        f"<b>Оплата и доставка:</b> {pay_name} (+{pay_price:,} руб)\n"
        f"<b>Доп. модуль:</b> {add_name} (+{add_price:,} руб)\n"
        "────────────────────────────────────\n"
        f"<b>ИТОГОВАЯ СМЕТА:</b> <b>{total_price:,} руб</b>\n"
        f"<b>Ориентировочный срок:</b> {timeline}\n\n"
        "<b>В стоимость включено:</b>\n"
        "• Полная передача исключительных прав на исходный код (ст. 1285 ГК РФ)\n"
        "• Соответствие требованиям 152-ФЗ (серверы в РФ, шифрование данных)\n"
        "• Развертывание и пусконаладочные работы под ключ\n"
        "• 15 дней гарантийной техподдержки после запуска\n\n"
        "Нажмите <b>«Зафиксировать смету и получить КП»</b>, чтобы закрепить условия и отправить расчет основателю студии:"
    )
    await safe_send_or_edit(call, text=result_text, reply_markup=get_calc_result_kb(), parse_mode="HTML")
    await call.answer()

# ─── ФИКСАЦИЯ СМЕТЫ И ОТПРАВКА ЗАЯВКИ ───

@router.callback_query(F.data == "calc_submit_order")
async def cb_calc_submit_order(call: CallbackQuery, state: FSMContext):
    await state.set_state(CalculatorStates.entering_contact)
    text = (
        "<b>ФИКСАЦИЯ СМЕТЫ И ПОЛУЧЕНИЕ КП</b>\n"
        "────────────────────────────────────\n"
        "Напишите ваше <b>Имя</b> и контакт для связи (Telegram @username или номер телефона).\n\n"
        "<i>Пример: Никита, @nicky_px, +7 999 123-45-67</i>"
    )
    await safe_send_or_edit(call, text=text, reply_markup=get_cancel_kb(), parse_mode="HTML")
    await call.answer()

@router.message(CalculatorStates.entering_contact)
async def msg_calc_entering_contact(message: Message, state: FSMContext):
    contact = (message.text or "").strip()
    data = await state.get_data()
    await state.clear()

    total_price = data.get("total_price", 0)
    prod_name = data.get("product_name", "D2C Мини-маркетплейс")
    int_name = data.get("integration_name", "Не указано")
    pay_name = data.get("payment_name", "Не указано")
    add_name = data.get("addon_name", "Не указано")
    timeline = data.get("timeline", "14-21 день")
    user = message.from_user

    # Уведомление пользователю
    await message.answer(
        text=(
            "<b>СМЕТА УСПЕШНО ЗАФИКСИРОВАНА</b>\n"
            "────────────────────────────────────\n"
            f"<b>Сумма расчета:</b> {total_price:,} руб\n"
            f"<b>Срок запуска:</b> {timeline}\n\n"
            f"Основатель студии (@{FOUNDER_USERNAME or 'Nicky_px'}) уже получил ваш расчет. "
            "Мы свяжемся с вами в течение рабочего дня для презентации архитектурного плана "
            "и подготовки официального коммерческого предложения."
        ),
        reply_markup=get_main_menu_kb(),
        parse_mode="HTML"
    )

    # Уведомление основателю (ADMIN_ID)
    admin_id = get_admin_id()
    if admin_id and message.bot:
        try:
            tg_handle = f"@{user.username}" if user.username else "без юзернейма"
            admin_text = (
                "<b>НОВАЯ ЗАЯВКА ИЗ КАЛЬКУЛЯТОРА СМЕТЫ (PXL BOT)</b>\n"
                "────────────────────────────\n"
                f"<b>Клиент:</b> {user.full_name} ({tg_handle})\n"
                f"<b>Указанный контакт:</b> {contact}\n"
                f"<b>Telegram ID:</b> <code>{user.id}</code>\n"
                "────────────────────────────\n"
                f"<b>Продукт:</b> {prod_name}\n"
                f"<b>Интеграция:</b> {int_name}\n"
                f"<b>Оплата/доставка:</b> {pay_name}\n"
                f"<b>Доп. модуль:</b> {add_name}\n"
                f"<b>ИТОГО СМЕТА:</b> <b>{total_price:,} руб</b>\n"
                f"<b>Срок:</b> {timeline}\n"
                "────────────────────────────\n"
                f"Дата заявки: {message.date.strftime('%d.%m.%Y %H:%M')}"
            )
            await message.bot.send_message(chat_id=admin_id, text=admin_text, parse_mode="HTML")
        except Exception as e:
            logger.error(f"Failed to alert admin about calculator order: {e}")

# ─── ЗАПИСЬ НА ЭКСПРЕСС-АУДИТ ───

@router.callback_query(F.data == "start_audit_order")
async def cb_start_audit_order(call: CallbackQuery, state: FSMContext):
    await state.set_state(AuditStates.entering_contact)
    text = (
        "<b>ЗАПИСЬ НА 20-МИНУТНЫЙ АРХИТЕКТУРНЫЙ АУДИТ</b>\n"
        "────────────────────────────────────\n"
        "Аудит проводит ведущий архитектор студии Никита Шацкий.\n\n"
        "<b>В рамках созвона:</b>\n"
        "• Разберем юнит-экономику ваших товаров и комиссии маркетплейсов\n"
        "• Рассчитаем потенциал возврата чистой маржи через собственный D2C канал\n"
        "• Составим пошаговую блок-схему запуска автономной платформы под ваш бренд\n\n"
        "Напишите ваше <b>Имя, нишу/бренд</b> и удобный контакт (Telegram @username или телефон):"
    )
    await safe_send_or_edit(call, text=text, reply_markup=get_cancel_kb(), parse_mode="HTML")
    await call.answer()

@router.message(AuditStates.entering_contact)
async def msg_audit_entering_contact(message: Message, state: FSMContext):
    contact = (message.text or "").strip()
    await state.clear()
    user = message.from_user

    await message.answer(
        text=(
            "<b>ЗАЯВКА НА АУДИТ ПРИНЯТА</b>\n"
            "────────────────────────────────────\n"
            "Основатель студии получил ваше обращение и напишет вам в Telegram "
            "для согласования удобного слота времени в календаре."
        ),
        reply_markup=get_main_menu_kb(),
        parse_mode="HTML"
    )

    admin_id = get_admin_id()
    if admin_id and message.bot:
        try:
            tg_handle = f"@{user.username}" if user.username else "без юзернейма"
            admin_text = (
                "<b>НОВАЯ ЗАПИСЬ НА 20-МИН АРХИТЕКТУРНЫЙ АУДИТ</b>\n"
                "────────────────────────────\n"
                f"<b>Клиент:</b> {user.full_name} ({tg_handle})\n"
                f"<b>Данные/Контакт:</b> {contact}\n"
                f"<b>Telegram ID:</b> <code>{user.id}</code>\n"
                f"Дата заявки: {message.date.strftime('%d.%m.%Y %H:%M')}"
            )
            await message.bot.send_message(chat_id=admin_id, text=admin_text, parse_mode="HTML")
        except Exception as e:
            logger.error(f"Failed to alert admin about audit order: {e}")

# ─── ОБЩИЙ ЗАКАЗ ПРОДУКТА ───

@router.callback_query(F.data == "start_order")
async def cb_start_order(call: CallbackQuery, state: FSMContext):
    await state.set_state(OrderStates.entering_details)
    text = (
        "<b>ЗАЯВКА НА РАЗРАБОТКУ РЕШЕНИЯ</b>\n"
        "────────────────────────────────────\n"
        "Кратко опишите вашу задачу или нишу (например: «Селлер одежды на WB, хотим запустить мини-апп с СБП и складом МойСклад»):\n\n"
        "<i>Или отправьте ссылку на ваш магазин / карточки товаров.</i>"
    )
    await safe_send_or_edit(call, text=text, reply_markup=get_cancel_kb(), parse_mode="HTML")
    await call.answer()

@router.message(OrderStates.entering_details)
async def msg_order_details(message: Message, state: FSMContext):
    await state.update_data(details=message.text.strip())
    await state.set_state(OrderStates.entering_contact)
    text = (
        "Отлично! Теперь укажите ваше <b>Имя</b> и контакт для связи (Telegram @username или номер телефона):"
    )
    await message.answer(text=text, reply_markup=get_cancel_kb(), parse_mode="HTML")

@router.message(OrderStates.entering_contact)
async def msg_order_contact(message: Message, state: FSMContext):
    contact = (message.text or "").strip()
    data = await state.get_data()
    details = data.get("details", "Не указаны")
    await state.clear()
    user = message.from_user

    await message.answer(
        text=(
            "<b>СПАСИБО! ВАША ЗАЯВКА ПЕРЕДАНА ОСНОВАТЕЛЮ</b>\n"
            "────────────────────────────────────\n"
            "Мы изучим описание вашей задачи и свяжемся с вами в Telegram "
            "для обсуждения сроков и архитектуры проекта."
        ),
        reply_markup=get_main_menu_kb(),
        parse_mode="HTML"
    )

    admin_id = get_admin_id()
    if admin_id and message.bot:
        try:
            tg_handle = f"@{user.username}" if user.username else "без юзернейма"
            admin_text = (
                "<b>НОВАЯ ЗАЯВКА НА РАЗРАБОТКУ (PXL BOT)</b>\n"
                "────────────────────────────\n"
                f"<b>Клиент:</b> {user.full_name} ({tg_handle})\n"
                f"<b>Контакт:</b> {contact}\n"
                f"<b>Telegram ID:</b> <code>{user.id}</code>\n"
                f"<b>Описание задачи:</b> {details}\n"
                f"Дата заявки: {message.date.strftime('%d.%m.%Y %H:%M')}"
            )
            await message.bot.send_message(chat_id=admin_id, text=admin_text, parse_mode="HTML")
        except Exception as e:
            logger.error(f"Failed to alert admin about order: {e}")
