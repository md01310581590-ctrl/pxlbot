# -*- coding: utf-8 -*-
import os
import html
import logging
from aiogram import Router, F, Bot
from aiogram.types import Message, CallbackQuery, FSInputFile
from aiogram.filters import CommandStart, CommandObject, Command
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
    get_channel_url,
    get_survey_zones_kb,
    get_survey_back_cancel_kb,
    get_survey_cost_kb,
    get_survey_tried_kb,
    get_survey_revenue_kb,
    get_survey_call_kb,
    get_survey_contact_kb,
    get_admin_panel_kb
)
from states import CalculatorStates, OrderStates, AuditStates, SurveyStates
from config import ADMIN_ID, FOUNDER_USERNAME
from smeta_generator import generate_smeta_docx
from survey_storage import (
    PROCESS_ZONE_OPTIONS,
    COST_IMPACT_OPTIONS,
    REVENUE_TIER_OPTIONS,
    save_survey_response,
    get_survey_stats,
    export_survey_excel
)

router = Router()
logger = logging.getLogger(__name__)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DYNAMIC_ADMIN_FILE = os.path.join(BASE_DIR, "admin_id.txt")
BONUS_DIR = os.path.join(BASE_DIR, "bonus_materials")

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

def is_admin_user(user_id: int) -> bool:
    return bool(user_id and user_id == get_admin_id())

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
    except Exception as e:
        if "message is not modified" in str(e).lower():
            return
        await call.message.answer(text=text, reply_markup=reply_markup, parse_mode=parse_mode)

async def send_bonus_materials(bot: Bot, chat_id: int) -> None:
    """Отправляет все файлы бонуса из папки bonus_materials (кроме README.txt)."""
    if not os.path.isdir(BONUS_DIR):
        return
    for fname in sorted(os.listdir(BONUS_DIR)):
        if fname.lower() == "readme.txt" or fname.startswith("."):
            continue
        fpath = os.path.join(BONUS_DIR, fname)
        if os.path.isfile(fpath):
            try:
                await bot.send_document(
                    chat_id=chat_id,
                    document=FSInputFile(fpath),
                    caption="🎁 <b>Материалы бонуса от Pxl Studio</b>",
                    parse_mode="HTML"
                )
            except Exception as e:
                logger.error(f"Failed to send bonus file {fname}: {e}")

MAIN_WELCOME_TEXT = (
    "💠 <b>PXL STUDIO — МИНИ-МАРКЕТПЛЕЙСЫ И D2C ПЛАТФОРМЫ</b>\n\n"
    "Инженерная студия разработки собственных e-commerce платформ для брендов "
    "и селлеров маркетплейсов (Wildberries, Ozon).\n\n"
    "🛠 <b>Что мы создаем:</b>\n"
    "• Автономные мини-маркетплейсы в Telegram (Web Apps)\n"
    "• Омниканальные платформы (Web-витрина + Telegram + 1C/МойСклад)\n"
    "• QR-мосты с упаковки товара для перевода покупателей в свою базу\n"
    "• Модули B2B Lead Intelligence и парсинга маркетплейсов (PxlData)\n\n"
    "⚡ <b>Ключевые преимущества:</b>\n"
    "• Возврат до 35% маржи, которую забирают комиссии площадок\n"
    "• Прием платежей через СБП с комиссией 0.4% вместо 25–30%\n"
    "• Полное юридическое отчуждение прав на исходный код (ст. 1285 ГК РФ)\n"
    "• Никаких конструкторов и ежемесячной аренды чужих движков\n\n"
    "👇 <b>Выберите интересующий раздел в меню ниже:</b>"
)

BONUS_GUIDE_TEXT = (
    "🎁 <b>ВАШ БОНУС ОТ PXL STUDIO ГОТОВ</b>\n\n"
    "📘 <b>РУКОВОДСТВО ДЛЯ СЕЛЛЕРА МАРКЕТПЛЕЙСОВ:</b>\n"
    "<i>«Как вернуть до 35% маржи и построить суверенный D2C канал без риска блокировок»</i>\n\n"
    "📉 <b>1. Структура скрытых потерь на маркетплейсах:</b>\n"
    "• Базовая комиссия категории: 18–28%\n"
    "• Эквайринг площадки: 1.5–2.5%\n"
    "• Логистика и хранение (КВВ): 7–14%\n"
    "• Принудительное участие в акциях и автоснижение цен: до 15%\n"
    "Итог: селлер отдает от 28% до 42% выручки посреднику за каждого повторного покупателя.\n\n"
    "📲 <b>2. Механика суверенного QR-моста:</b>\n"
    "• В упаковку каждого товара вкладывается брендированная карточка с полезным действием "
    "(расширенная гарантия, инструкция, подарок к следующему заказу).\n"
    "• Сканирование QR ведет в ваш собственный мини-маркетплейс в Telegram.\n"
    "• Покупатель авторизуется в 1 клик, а его контакт навсегда закрепляется в вашей CRM.\n\n"
    "💰 <b>3. Экономика собственных повторных продаж:</b>\n"
    "• Комиссия СБП: всего 0.4% (экономия более 20–30% чистой маржи на каждом повторном чеке).\n"
    "• LTV покупателя остается в вашей компании, а не растворяется в каталоге конкурентов.\n\n"
    "✅ <b>4. Чеклист 5 шагов запуска за 14 дней:</b>\n"
    "1. Определение пула высокомаржинальных SKU с частыми повторными заказами.\n"
    "2. Настройка выгрузки каталога и остатков из МойСклад / 1С / Таблицы.\n"
    "3. Развертывание Telegram Web App с быстрой корзиной и оплатой СБП.\n"
    "4. Печать первой партии вкладышей с уникальным QR-кодом.\n"
    "5. Запуск триггерных автоворонок дожима и начисления баллов за повторный заказ.\n\n"
    "💡 Хотите разобрать экономику вашего бренда с руководителем студии? "
    "Запишитесь на бесплатный 20-минутный экспресс-аудит:"
)

# ─── КОМАНДА /START ───

@router.message(CommandStart())
async def cmd_start(message: Message, command: CommandObject, state: FSMContext):
    await state.clear()
    save_admin_id_if_founder(message.from_user)
    user = message.from_user
    args = (command.args or "").strip().lower()

    if args in ["survey", "survey_bonus", "custdev"]:
        await state.set_state(SurveyStates.choosing_zones)
        await state.update_data(selected_zones=[])
        await message.answer(
            text=(
                "📋 <b>КОРОТКИЙ ОПРОС ДЛЯ СЕЛЛЕРОВ И БРЕНДОВ (1–2 МИН)</b>\n\n"
                "После прохождения бот сразу выдаст вам <b>персональный бонус</b>.\n\n"
                "<b>Шаг 1 из 4:</b> В каком процессе сейчас больше всего ручного труда, хаоса или потерь денег?\n"
                "<i>Можно выбрать один или несколько вариантов, затем нажмите «Далее →»:</i>"
            ),
            reply_markup=get_survey_zones_kb([], PROCESS_ZONE_OPTIONS),
            parse_mode="HTML"
        )
        return

    if args == "bonus":
        await message.answer(
            text=BONUS_GUIDE_TEXT,
            reply_markup=get_bonus_kb(),
            parse_mode="HTML"
        )
        if message.bot:
            await send_bonus_materials(message.bot, message.chat.id)

        admin_id = get_admin_id()
        if admin_id and message.bot:
            try:
                username_str = f"@{user.username}" if user.username else "без юзернейма"
                alert_text = (
                    "🎁 <b>НОВЫЙ ПОЛЬЗОВАТЕЛЬ ЗАБРАЛ БОНУС С САЙТА</b>\n\n"
                    f"<b>Имя:</b> {html.escape(user.full_name or '')}\n"
                    f"<b>Telegram:</b> {username_str}\n"
                    f"<b>User ID:</b> <code>{user.id}</code>\n"
                    f"<b>Источник:</b> CustDev опрос (сайт Pxl Studio)"
                )
                await message.bot.send_message(chat_id=admin_id, text=alert_text, parse_mode="HTML")
            except Exception as e:
                logger.error(f"Failed to alert admin about bonus claim: {e}")
        return

    await message.answer(
        text=MAIN_WELCOME_TEXT,
        reply_markup=get_main_menu_kb(is_admin=is_admin_user(user.id)),
        parse_mode="HTML"
    )

@router.callback_query(F.data == "to_main_menu")
async def cb_main_menu(call: CallbackQuery, state: FSMContext):
    await state.clear()
    await safe_send_or_edit(
        call,
        text=MAIN_WELCOME_TEXT,
        reply_markup=get_main_menu_kb(is_admin=is_admin_user(call.from_user.id)),
        parse_mode="HTML"
    )
    await call.answer()

# ─── ТАРИФЫ И ПРОДУКТЫ ───

@router.callback_query(F.data == "services_menu")
async def cb_services_menu(call: CallbackQuery):
    text = (
        "💎 <b>ПРОДУКТОВАЯ ЛИНЕЙКА И ТАРИФЫ PXL STUDIO</b>\n\n"
        "🛍 <b>1. D2C Мини-маркетплейс в Telegram (от 180 000 ₽)</b>\n"
        "Полноценный интернет-магазин внутри мессенджера (Telegram Web App). "
        "Каталог с фильтрами, модификации, корзина, нативная оплата через СБП (0.4%) "
        "и автосинхронизация остатков с МойСклад / 1С.\n"
        "<i>Срок запуска: 14–21 день.</i>\n\n"
        "🌐 <b>2. Омниканальная экосистема Web + TG (от 480 000 ₽)</b>\n"
        "Единая торговая платформа: быстрая web-витрина для поискового трафика + "
        "мобильное приложение в Telegram. Сквозная корзина, профиль покупателя, "
        "интеграция со СДЭК/Boxberry и отчуждение прав на исходный код (ст. 1285 ГК РФ).\n"
        "<i>Срок запуска: 30–45 дней.</i>\n\n"
        "📊 <b>3. PxlData: парсинг и B2B аналитика (от 50 000 ₽/мес или 120 000 ₽ под ключ)</b>\n"
        "Автоматический мониторинг цен конкурентов, остатков и позиций в категориях WB/Ozon. "
        "Сбор контактов ЛПР и поставщиков для B2B продаж.\n\n"
        "📅 <b>4. Архитектурный экспресс-аудит (0 ₽ / 20 минут)</b>\n"
        "Анализ вашей юнит-экономики, расчет объема маржи, возвращаемой с комиссий маркетплейсов, "
        "и готовая блок-схема запуска платформы под ваш бизнес.\n\n"
        "👇 Выберите тариф для подробного ознакомления:"
    )
    await safe_send_or_edit(call, text=text, reply_markup=get_services_kb(), parse_mode="HTML")
    await call.answer()

@router.callback_query(F.data == "service_marketplace")
async def cb_service_marketplace(call: CallbackQuery):
    text = (
        "🛍 <b>ТАРИФ: D2C МИНИ-МАРКЕТПЛЕЙС В TELEGRAM</b>\n\n"
        "💰 <b>Стоимость:</b> от 180 000 ₽ (фиксированная смета)\n"
        "⏱ <b>Срок реализации:</b> 14–21 рабочий день\n\n"
        "✅ <b>Что входит в поставку:</b>\n"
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
        "🌐 <b>ТАРИФ: ОМНИКАНАЛЬНАЯ ЭКОСИСТЕМА (WEB + TELEGRAM)</b>\n\n"
        "💰 <b>Стоимость:</b> от 480 000 ₽\n"
        "⏱ <b>Срок реализации:</b> 30–45 рабочих дней\n\n"
        "✅ <b>Что входит в поставку:</b>\n"
        "• Высокоскоростная Web-витрина для SEO-трафика и контекстной рекламы\n"
        "• Интегрированное Web App приложение в Telegram с общей корзиной\n"
        "• Единый клиентский профиль и баланс баллов программы лояльности\n"
        "• Двусторонняя синхронизация с 1С:УТ / МойСклад в реальном времени\n"
        "• Интеграция служб доставки: СДЭК, Boxberry, Почта России (трекинг)\n"
        "• Механика QR-моста для перевода покупателей с упаковки маркетплейсов\n"
        "• Триггерные цепочки повторных продаж при падении остатка у клиента\n"
        "• Полный юридический пакет: договор отчуждения прав (ст. 1285 ГК РФ) и NDA"
    )
    await safe_send_or_edit(call, text=text, reply_markup=get_single_service_kb(), parse_mode="HTML")
    await call.answer()

@router.callback_query(F.data == "service_pxldata")
async def cb_service_pxldata(call: CallbackQuery):
    text = (
        "📊 <b>МОДУЛЬ: PXLDATA (ПАРСИНГ И B2B LEAD INTELLIGENCE)</b>\n\n"
        "💰 <b>Стоимость:</b> от 50 000 ₽/мес или 120 000 ₽ под ключ\n"
        "⏱ <b>Срок внедрения:</b> 7–10 дней\n\n"
        "⚙️ <b>Возможности системы:</b>\n"
        "• Непрерывный мониторинг цен, СПП и остатков конкурентов на WB и Ozon\n"
        "• Сбор базы селлеров с оборотом от 1 млн ₽/мес с верификацией контактов\n"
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
        "🏛 <b>ШОУРУМ АРХИТЕКТУРНЫХ РЕШЕНИЙ PXL STUDIO</b>\n\n"
        "Ознакомьтесь с реализованными проектами и архитектурными стендами студии:\n\n"
        "🛍 <b>1. E-Commerce D2C:</b> собственный мини-маркетплейс в Telegram с корзиной и СБП.\n"
        "🚘 <b>2. Автобизнес:</b> система записи, онлайн-калькулятор ТО и складской учет.\n"
        "⚖️ <b>3. LegalTech:</b> платформа безопасных сделок с эскроу-логикой.\n"
        "🌾 <b>4. AgroTech:</b> B2B-трейдинг сельхозпродукции с биржевым стаканом цен.\n\n"
        "👇 Выберите интересующий кейс для просмотра деталей:"
    )
    await safe_send_or_edit(call, text=text, reply_markup=get_showroom_kb(), parse_mode="HTML")
    await call.answer()

@router.callback_query(F.data == "case_miniapp")
async def cb_case_miniapp(call: CallbackQuery):
    text = (
        "🛍 <b>КЕЙС: E-COMMERCE D2C МИНИ-МАРКЕТПЛЕЙС</b>\n\n"
        "🎯 <b>Задача:</b> Селлер одежды с оборотом 12 млн ₽/мес на Wildberries терял "
        "до 32% на комиссиях площадки при высокой доле повторных покупок.\n\n"
        "⚙️ <b>Решение:</b>\n"
        "• Развернут Telegram Web App каталог с удобной фильтрацией по размерам и цветам\n"
        "• В посылки добавлен вкладыш с QR-кодом на скидку 10% на повторный заказ\n"
        "• Подключена оплата через СБП (комиссия 0.4%)\n"
        "• Настроена синхронизация остатков с МойСклад\n\n"
        "📈 <b>Результат за 3 месяца:</b>\n"
        "• 2 840 постоянных клиентов переведены в собственную базу\n"
        "• 24.2% заказов теперь оформляются напрямую без комиссий маркетплейса\n"
        "• Чистая сохраненная маржа: +680 000 ₽ ежемесячно"
    )
    await safe_send_or_edit(call, text=text, reply_markup=get_single_case_kb(), parse_mode="HTML")
    await call.answer()

@router.callback_query(F.data == "show_demo_auto")
async def cb_case_auto(call: CallbackQuery):
    text = (
        "🚘 <b>КЕЙС: АВТОБИЗНЕС И ДЕТЕЙЛИНГ</b>\n\n"
        "🎯 <b>Задача:</b> Автоматизировать расчет сметы на ТО и детейлинг с учетом марки, "
        "модели и года выпуска авто, разгрузив мастеров-приемщиков.\n\n"
        "⚙️ <b>Решение:</b>\n"
        "• Разработан интерактивный конфигуратор услуг с моментальным расчетом стоимости\n"
        "• Интеграция с базой запчастей и нормами времени\n"
        "• Автоматическая отправка коммерческого предложения в Word/PDF\n"
        "• Бронирование слота на подъемник с напоминанием за 2 часа\n\n"
        "📈 <b>Результат:</b> Время оформления заявки сократилось с 25 минут до 2 минут, "
        "конверсия из расчета в визит выросла на 38%."
    )
    await safe_send_or_edit(call, text=text, reply_markup=get_single_case_kb(), parse_mode="HTML")
    await call.answer()

@router.callback_query(F.data == "case_legal")
async def cb_case_legal(call: CallbackQuery):
    text = (
        "⚖️ <b>КЕЙС: LEGALTECH «ЮРБИРЖА» (ESCROW & B2B)</b>\n\n"
        "🎯 <b>Задача:</b> Создать безопасную среду для заказа юридических услуг с "
        "автоматическим депонированием средств и электронным актированием.\n\n"
        "⚙️ <b>Решение:</b>\n"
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
        "🌾 <b>КЕЙС: AGROTECH «АГРОТЕРМИНАЛ» (B2B ТРЕЙДИНГ)</b>\n\n"
        "🎯 <b>Задача:</b> Автоматизировать оптовые закупки зерновых культур у сельхозпроизводителей "
        "с динамическим биржевым ценообразованием.\n\n"
        "⚙️ <b>Решение:</b>\n"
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
        "🧮 <b>ИНТЕРАКТИВНЫЙ КАЛЬКУЛЯТОР СМЕТЫ PXL STUDIO</b>\n\n"
        "<b>Шаг 1 из 4:</b> Выберите базовый продукт проекта:\n\n"
        "• 🛍 <b>D2C Мини-маркетплейс в Telegram</b> — витрина, корзина, СБП 0.4% (от 180 000 ₽)\n"
        "• 🌐 <b>Омниканальная экосистема Web + TG</b> — веб-сайт + TG Web App (от 480 000 ₽)\n"
        "• 📊 <b>PxlData аналитика</b> — мониторинг конкурентов и парсинг (от 120 000 ₽)\n"
        "• 📅 <b>Архитектурный аудит</b> — анализ маржи и схема архитектуры (0 ₽)"
    )
    await safe_send_or_edit(call, text=text, reply_markup=get_calc_product_kb(), parse_mode="HTML")
    await call.answer()

@router.callback_query(CalculatorStates.choosing_product, F.data.startswith("calc_prod_"))
async def cb_calc_step1(call: CallbackQuery, state: FSMContext):
    prod_code = call.data.replace("calc_prod_", "")
    prices = {
        "marketplace": ("D2C Мини-маркетплейс в TG", 180000, "14–21 день"),
        "omni": ("Омниканальная платформа Web+TG", 480000, "30–45 дней"),
        "pxldata": ("PxlData модуль парсинга", 120000, "10–14 дней"),
        "audit": ("Архитектурный экспресс-аудит", 0, "1–2 дня")
    }
    prod_name, prod_price, prod_time = prices.get(prod_code, ("Мини-маркетплейс", 180000, "14–21 день"))
    await state.update_data(
        product_code=prod_code,
        product_name=prod_name,
        base_price=prod_price,
        timeline=prod_time
    )

    await state.set_state(CalculatorStates.choosing_integration)
    text = (
        f"✅ Выбран продукт: <b>{prod_name}</b> ({prod_price:,} ₽)\n\n"
        "<b>Шаг 2 из 4:</b> Выберите способ синхронизации остатков и склада:\n\n"
        "• 📦 <b>МойСклад</b> (+35 000 ₽) — двусторонний обмен по REST API\n"
        "• 🏢 <b>1С:Предприятие / УТ</b> (+55 000 ₽) — интеграция с конфигурациями 1С\n"
        "• 📑 <b>Google Sheets / Excel</b> (+15 000 ₽) — простое ведение каталога\n"
        "• ⚡ <b>Без внешней синхронизации</b> (0 ₽) — управление через админку"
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
        f"✅ Интеграция: <b>{int_name}</b> (+{int_price:,} ₽)\n\n"
        "<b>Шаг 3 из 4:</b> Оплата и логистика заказов:\n\n"
        "• 💳 <b>СБП 0.4% QR + Банковские карты</b> (+20 000 ₽)\n"
        "• 🚚 <b>Расчет доставки СДЭК / Boxberry</b> (+30 000 ₽)\n"
        "• 🔥 <b>СБП + Карты + Доставка под ключ</b> (+45 000 ₽)\n"
        "• 🤝 <b>Ручная обработка менеджером</b> (0 ₽)"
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
        f"✅ Оплата/логистика: <b>{pay_name}</b> (+{pay_price:,} ₽)\n\n"
        "<b>Шаг 4 из 4:</b> Дополнительные модули масштабирования:\n\n"
        "• 📲 <b>QR-мост с упаковки товара</b> (+25 000 ₽) — система вкладышей и трекинга\n"
        "• 🎁 <b>Программа лояльности</b> (+40 000 ₽) — баллы, кэшбэк и уровни клиентов\n"
        "• 🎨 <b>Индивидуальный UI/UX дизайн</b> (+50 000 ₽) — интерфейс под гайдлайн бренда\n"
        "• ⚙️ <b>Базовая комплектация</b> (0 ₽)"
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
    timeline = data.get("timeline", "14–21 день")

    result_text = (
        "📊 <b>ИТОГОВЫЙ РАСЧЕТ СМЕТЫ ПРОЕКТА</b>\n\n"
        f"• <b>Продукт:</b> {prod_name} ({base_price:,} ₽)\n"
        f"• <b>Склад/учет:</b> {int_name} (+{int_price:,} ₽)\n"
        f"• <b>Оплата и доставка:</b> {pay_name} (+{pay_price:,} ₽)\n"
        f"• <b>Доп. модуль:</b> {add_name} (+{add_price:,} ₽)\n\n"
        f"💰 <b>ИТОГОВАЯ СМЕТА:</b> <b>{total_price:,} ₽</b>\n"
        f"⏱ <b>Ориентировочный срок:</b> {timeline}\n\n"
        "🛡 <b>В стоимость включено:</b>\n"
        "• Полная передача исключительных прав на исходный код (ст. 1285 ГК РФ)\n"
        "• Соответствие требованиям 152-ФЗ (серверы в РФ, шифрование данных)\n"
        "• Развертывание и пусконаладочные работы под ключ\n"
        "• 15 дней гарантийной техподдержки после запуска\n\n"
        "👇 Нажмите <b>«Зафиксировать смету и получить КП»</b>, чтобы сформировать официальный Word-документ и отправить расчет руководителю студии:"
    )
    await safe_send_or_edit(call, text=result_text, reply_markup=get_calc_result_kb(), parse_mode="HTML")
    await call.answer()

# ─── ФИКСАЦИЯ СМЕТЫ И ОТПРАВКА ЗАЯВКИ + WORD КП ───

@router.callback_query(F.data == "calc_submit_order")
async def cb_calc_submit_order(call: CallbackQuery, state: FSMContext):
    await state.set_state(CalculatorStates.entering_contact)
    text = (
        "📄 <b>ФИКСАЦИЯ СМЕТЫ И ФОРМИРОВАНИЕ КП (WORD)</b>\n\n"
        "Напишите ваше <b>Имя</b> и контакт для связи (Telegram @username или номер телефона).\n"
        "Сразу после этого бот сформирует официальное КП/Смету в формате <b>.docx</b> и отправит вам!\n\n"
        "<i>Пример: Сергей, @sergey_ecom, +7 999 123-45-67</i>"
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
    timeline = data.get("timeline", "14–21 день")
    user = message.from_user

    # Генерация официального Word-документа КП и Сметы
    docx_path = None
    try:
        docx_path = generate_smeta_docx(data, client_contact=contact)
    except Exception as e:
        logger.error(f"Failed to generate smeta docx: {e}")

    # Уведомление пользователю
    await message.answer(
        text=(
            "✅ <b>СМЕТА УСПЕШНО ЗАФИКСИРОВАНА</b>\n\n"
            f"💰 <b>Сумма расчета:</b> {total_price:,} ₽\n"
            f"⏱ <b>Срок запуска:</b> {timeline}\n\n"
            f"Руководитель студии (@{FOUNDER_USERNAME or 'Nicky_pxl'}) уже получил ваш расчет. "
            "Мы свяжемся с вами в течение рабочего дня для презентации архитектурного плана."
        ),
        reply_markup=get_main_menu_kb(),
        parse_mode="HTML"
    )

    # Отправка Word-документа клиенту
    if docx_path and os.path.exists(docx_path):
        try:
            await message.answer_document(
                document=FSInputFile(docx_path),
                caption="📄 <b>Ваше коммерческое предложение и смета проекта (Pxl Studio)</b>",
                parse_mode="HTML"
            )
        except Exception as e:
            logger.error(f"Failed to send docx to user: {e}")

    # Уведомление руководителю студии (ADMIN_ID)
    admin_id = get_admin_id()
    if admin_id and message.bot:
        try:
            tg_handle = f"@{user.username}" if user.username else "без юзернейма"
            admin_text = (
                "🔥 <b>НОВАЯ ЗАЯВКА ИЗ КАЛЬКУЛЯТОРА СМЕТЫ (PXL STUDIO)</b>\n\n"
                f"👤 <b>Клиент:</b> {user.full_name} ({tg_handle})\n"
                f"📞 <b>Указанный контакт:</b> {contact}\n"
                f"🆔 <b>Telegram ID:</b> <code>{user.id}</code>\n\n"
                f"🛍 <b>Продукт:</b> {prod_name}\n"
                f"📦 <b>Интеграция:</b> {int_name}\n"
                f"💳 <b>Оплата/доставка:</b> {pay_name}\n"
                f"✨ <b>Доп. модуль:</b> {add_name}\n"
                f"💰 <b>ИТОГО СМЕТА:</b> <b>{total_price:,} ₽</b>\n"
                f"⏱ <b>Срок:</b> {timeline}\n\n"
                f"🕒 Дата заявки: {message.date.strftime('%d.%m.%Y %H:%M')}"
            )
            await message.bot.send_message(chat_id=admin_id, text=admin_text, parse_mode="HTML")

            if docx_path and os.path.exists(docx_path):
                await message.bot.send_document(
                    chat_id=admin_id,
                    document=FSInputFile(docx_path),
                    caption=f"📄 КП_Смета для {user.full_name} ({contact})"
                )
        except Exception as e:
            logger.error(f"Failed to alert admin about calculator order: {e}")

    # Очистка временного файла
    if docx_path and os.path.exists(docx_path):
        try:
            os.remove(docx_path)
        except Exception:
            pass

# ─── ЗАПИСЬ НА ЭКСПРЕСС-АУДИТ ───

@router.callback_query(F.data == "start_audit_order")
async def cb_start_audit_order(call: CallbackQuery, state: FSMContext):
    await state.set_state(AuditStates.entering_contact)
    text = (
        "📅 <b>ЗАПИСЬ НА 20-МИНУТНЫЙ АРХИТЕКТУРНЫЙ АУДИТ</b>\n\n"
        "Аудит проводит руководитель и ведущий архитектор студии.\n\n"
        "🔍 <b>В рамках созвона:</b>\n"
        "• Разберем юнит-экономику ваших товаров и комиссии маркетплейсов\n"
        "• Рассчитаем потенциал возврата чистой маржи через собственный D2C канал\n"
        "• Составим пошаговую блок-схему запуска автономной платформы под ваш бренд\n\n"
        "👇 Напишите ваше <b>Имя, нишу/бренд</b> и удобный контакт (Telegram @username или телефон):"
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
            "✅ <b>ЗАЯВКА НА АУДИТ ПРИНЯТА</b>\n\n"
            "Руководитель студии получил ваше обращение и напишет вам в Telegram "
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
                "📅 <b>НОВАЯ ЗАПИСЬ НА 20-МИН АУДИТ (PXL STUDIO)</b>\n\n"
                f"👤 <b>Клиент:</b> {user.full_name} ({tg_handle})\n"
                f"📞 <b>Данные/Контакт:</b> {contact}\n"
                f"🆔 <b>Telegram ID:</b> <code>{user.id}</code>\n"
                f"🕒 Дата заявки: {message.date.strftime('%d.%m.%Y %H:%M')}"
            )
            await message.bot.send_message(chat_id=admin_id, text=admin_text, parse_mode="HTML")
        except Exception as e:
            logger.error(f"Failed to alert admin about audit order: {e}")

# ─── ОБЩИЙ ЗАКАЗ ПРОДУКТА ───

@router.callback_query(F.data == "start_order")
async def cb_start_order(call: CallbackQuery, state: FSMContext):
    await state.set_state(OrderStates.entering_details)
    text = (
        "⚡ <b>ЗАЯВКА НА РАЗРАБОТКУ РЕШЕНИЯ</b>\n\n"
        "Кратко опишите вашу задачу или нишу (например: «Селлер одежды на WB, хотим запустить мини-апп с СБП и складом МойСклад»):\n\n"
        "<i>Или отправьте ссылку на ваш магазин / карточки товаров.</i>"
    )
    await safe_send_or_edit(call, text=text, reply_markup=get_cancel_kb(), parse_mode="HTML")
    await call.answer()

@router.message(OrderStates.entering_details)
async def msg_order_details(message: Message, state: FSMContext):
    await state.update_data(details=(message.text or "").strip())
    await state.set_state(OrderStates.entering_contact)
    text = (
        "👍 Отлично! Теперь укажите ваше <b>Имя</b> и контакт для связи (Telegram @username или номер телефона):"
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
            "✅ <b>СПАСИБО! ВАША ЗАЯВКА ПЕРЕДАНА РУКОВОДИТЕЛЮ СТУДИИ</b>\n\n"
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
                "⚡ <b>НОВАЯ ЗАЯВКА НА РАЗРАБОТКУ (PXL STUDIO)</b>\n\n"
                f"👤 <b>Клиент:</b> {user.full_name} ({tg_handle})\n"
                f"📞 <b>Контакт:</b> {contact}\n"
                f"🆔 <b>Telegram ID:</b> <code>{user.id}</code>\n"
                f"📝 <b>Описание задачи:</b> {details}\n"
                f"🕒 Дата заявки: {message.date.strftime('%d.%m.%Y %H:%M')}"
            )
            await message.bot.send_message(chat_id=admin_id, text=admin_text, parse_mode="HTML")
        except Exception as e:
            logger.error(f"Failed to alert admin about order: {e}")

# ─── ВСТРОЕННЫЙ CUSTDEV ОПРОС ЗА БОНУС ───

SURVEY_STEP1_TEXT = (
    "📋 <b>КОРОТКИЙ ОПРОС ДЛЯ СЕЛЛЕРОВ И БРЕНДОВ (1–2 МИН)</b>\n\n"
    "После прохождения бот сразу выдаст вам <b>персональный бонус</b>.\n\n"
    "<b>Шаг 1 из 4:</b> В каком процессе сейчас больше всего ручного труда, хаоса или потерь денег?\n"
    "<i>Выберите один или несколько вариантов, затем нажмите «Далее →»:</i>"
)

SURVEY_STEP2_TEXT = (
    "✍️ <b>Шаг 2 из 4:</b> Опишите задачу, которую вы сейчас решаете «костылями» или не решаете вообще.\n\n"
    "<i>Вспомните последнюю ситуацию, когда вы потеряли деньги, маржу или часы работы команды из-за отсутствия нормального инструмента (минимум 5 символов):</i>"
)

SURVEY_STEP3_COST_TEXT = (
    "💸 <b>Шаг 3 из 4:</b> Во сколько примерно обходится эта проблема (в деньгах или часах команды)?"
)

SURVEY_STEP3_TRIED_TEXT = (
    "🛠 <b>Уточнение (необязательно):</b> Какие сервисы или таблицы уже пробовали и почему они не подошли?\n\n"
    "<i>Напишите текстом или нажмите «Пропустить этот шаг →»:</i>"
)

SURVEY_STEP4_REV_TEXT = (
    "📊 <b>Шаг 4 из 4:</b> Текущий оборот бизнеса в месяц:"
)

SURVEY_STEP4_CALL_TEXT = (
    "📞 <b>Почти готово!</b> Готовы созвониться на 15 минут с руководителем студии, "
    "чтобы подробнее разобрать задачу и первым протестировать прототип?"
)

SURVEY_STEP4_CONTACT_TEXT = (
    "🎁 <b>Последний шаг:</b> Укажите ваш Telegram @username, номер телефона или контакт в MAX, "
    "куда прислать персональный бонус и доступ к тестированию:\n\n"
    "<i>Можно нажать кнопку ниже, чтобы подставить ваш текущий Telegram-ник.</i>"
)

@router.callback_query(F.data == "start_survey")
async def cb_start_survey(call: CallbackQuery, state: FSMContext):
    await state.clear()
    await state.set_state(SurveyStates.choosing_zones)
    await state.update_data(selected_zones=[])
    await safe_send_or_edit(
        call,
        text=SURVEY_STEP1_TEXT,
        reply_markup=get_survey_zones_kb([], PROCESS_ZONE_OPTIONS),
        parse_mode="HTML"
    )
    await call.answer()

@router.callback_query(SurveyStates.choosing_zones, F.data.startswith("survey_zone_toggle_"))
async def cb_survey_zone_toggle(call: CallbackQuery, state: FSMContext):
    try:
        idx = int(call.data.replace("survey_zone_toggle_", ""))
    except ValueError:
        await call.answer()
        return

    data = await state.get_data()
    selected = list(data.get("selected_zones", []))
    if idx in selected:
        selected.remove(idx)
    elif 0 <= idx < len(PROCESS_ZONE_OPTIONS):
        selected.append(idx)
    selected.sort()

    await state.update_data(selected_zones=selected)
    await safe_send_or_edit(
        call,
        text=SURVEY_STEP1_TEXT,
        reply_markup=get_survey_zones_kb(selected, PROCESS_ZONE_OPTIONS),
        parse_mode="HTML"
    )
    await call.answer()

@router.callback_query(SurveyStates.choosing_zones, F.data == "survey_zone_next")
async def cb_survey_zone_next(call: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    selected = data.get("selected_zones", [])
    if not selected:
        await call.answer("Выберите хотя бы один вариант", show_alert=True)
        return
    await state.set_state(SurveyStates.entering_problem)
    await safe_send_or_edit(
        call,
        text=SURVEY_STEP2_TEXT,
        reply_markup=get_survey_back_cancel_kb("survey_back_to_zones"),
        parse_mode="HTML"
    )
    await call.answer()

@router.callback_query(F.data == "survey_back_to_zones")
async def cb_survey_back_zones(call: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    selected = list(data.get("selected_zones", []))
    await state.set_state(SurveyStates.choosing_zones)
    await safe_send_or_edit(
        call,
        text=SURVEY_STEP1_TEXT,
        reply_markup=get_survey_zones_kb(selected, PROCESS_ZONE_OPTIONS),
        parse_mode="HTML"
    )
    await call.answer()

@router.message(SurveyStates.entering_problem)
async def msg_survey_problem(message: Message, state: FSMContext):
    text_val = (message.text or "").strip()
    if len(text_val) < 5:
        await message.answer(
            text="⚠️ Пожалуйста, опишите задачу чуть подробнее (минимум 5 символов):",
            reply_markup=get_survey_back_cancel_kb("survey_back_to_zones"),
            parse_mode="HTML"
        )
        return
    await state.update_data(problem_text=text_val)
    await state.set_state(SurveyStates.choosing_cost)
    await message.answer(
        text=SURVEY_STEP3_COST_TEXT,
        reply_markup=get_survey_cost_kb(COST_IMPACT_OPTIONS),
        parse_mode="HTML"
    )

@router.callback_query(F.data == "survey_back_to_problem")
async def cb_survey_back_problem(call: CallbackQuery, state: FSMContext):
    await state.set_state(SurveyStates.entering_problem)
    await safe_send_or_edit(
        call,
        text=SURVEY_STEP2_TEXT,
        reply_markup=get_survey_back_cancel_kb("survey_back_to_zones"),
        parse_mode="HTML"
    )
    await call.answer()

@router.callback_query(SurveyStates.choosing_cost, F.data.startswith("survey_cost_"))
async def cb_survey_cost(call: CallbackQuery, state: FSMContext):
    try:
        idx = int(call.data.replace("survey_cost_", ""))
        cost_val = COST_IMPACT_OPTIONS[idx]
    except (ValueError, IndexError):
        await call.answer()
        return

    await state.update_data(cost_impact=cost_val)
    await state.set_state(SurveyStates.entering_tried_tools)
    await safe_send_or_edit(
        call,
        text=SURVEY_STEP3_TRIED_TEXT,
        reply_markup=get_survey_tried_kb(),
        parse_mode="HTML"
    )
    await call.answer()

@router.callback_query(F.data == "survey_back_to_cost")
async def cb_survey_back_cost(call: CallbackQuery, state: FSMContext):
    await state.set_state(SurveyStates.choosing_cost)
    await safe_send_or_edit(
        call,
        text=SURVEY_STEP3_COST_TEXT,
        reply_markup=get_survey_cost_kb(COST_IMPACT_OPTIONS),
        parse_mode="HTML"
    )
    await call.answer()

@router.callback_query(SurveyStates.entering_tried_tools, F.data == "survey_skip_tried")
async def cb_survey_skip_tried(call: CallbackQuery, state: FSMContext):
    await state.update_data(tried_tools="")
    await state.set_state(SurveyStates.choosing_revenue)
    await safe_send_or_edit(
        call,
        text=SURVEY_STEP4_REV_TEXT,
        reply_markup=get_survey_revenue_kb(REVENUE_TIER_OPTIONS),
        parse_mode="HTML"
    )
    await call.answer()

@router.message(SurveyStates.entering_tried_tools)
async def msg_survey_tried(message: Message, state: FSMContext):
    await state.update_data(tried_tools=(message.text or "").strip())
    await state.set_state(SurveyStates.choosing_revenue)
    await message.answer(
        text=SURVEY_STEP4_REV_TEXT,
        reply_markup=get_survey_revenue_kb(REVENUE_TIER_OPTIONS),
        parse_mode="HTML"
    )

@router.callback_query(F.data == "survey_back_to_tried")
async def cb_survey_back_tried(call: CallbackQuery, state: FSMContext):
    await state.set_state(SurveyStates.entering_tried_tools)
    await safe_send_or_edit(
        call,
        text=SURVEY_STEP3_TRIED_TEXT,
        reply_markup=get_survey_tried_kb(),
        parse_mode="HTML"
    )
    await call.answer()

@router.callback_query(SurveyStates.choosing_revenue, F.data.startswith("survey_rev_"))
async def cb_survey_revenue(call: CallbackQuery, state: FSMContext):
    try:
        idx = int(call.data.replace("survey_rev_", ""))
        rev_val = REVENUE_TIER_OPTIONS[idx]
    except (ValueError, IndexError):
        await call.answer()
        return

    await state.update_data(revenue_tier=rev_val)
    await state.set_state(SurveyStates.choosing_call_consent)
    await safe_send_or_edit(
        call,
        text=SURVEY_STEP4_CALL_TEXT,
        reply_markup=get_survey_call_kb(),
        parse_mode="HTML"
    )
    await call.answer()

@router.callback_query(F.data == "survey_back_to_rev")
async def cb_survey_back_rev(call: CallbackQuery, state: FSMContext):
    await state.set_state(SurveyStates.choosing_revenue)
    await safe_send_or_edit(
        call,
        text=SURVEY_STEP4_REV_TEXT,
        reply_markup=get_survey_revenue_kb(REVENUE_TIER_OPTIONS),
        parse_mode="HTML"
    )
    await call.answer()

@router.callback_query(SurveyStates.choosing_call_consent, F.data.in_(["survey_call_yes", "survey_call_no"]))
async def cb_survey_call(call: CallbackQuery, state: FSMContext):
    call_consent = call.data == "survey_call_yes"
    await state.update_data(call_consent=call_consent)
    await state.set_state(SurveyStates.entering_contact)
    await safe_send_or_edit(
        call,
        text=SURVEY_STEP4_CONTACT_TEXT,
        reply_markup=get_survey_contact_kb(call.from_user.username),
        parse_mode="HTML"
    )
    await call.answer()

@router.callback_query(F.data == "survey_back_to_call")
async def cb_survey_back_call(call: CallbackQuery, state: FSMContext):
    await state.set_state(SurveyStates.choosing_call_consent)
    await safe_send_or_edit(
        call,
        text=SURVEY_STEP4_CALL_TEXT,
        reply_markup=get_survey_call_kb(),
        parse_mode="HTML"
    )
    await call.answer()

async def _finalize_survey(bot: Bot, chat_id: int, user, state: FSMContext, contact: str) -> None:
    data = await state.get_data()
    await state.clear()

    selected_indices = data.get("selected_zones", [])
    zones = [PROCESS_ZONE_OPTIONS[i] for i in selected_indices if 0 <= i < len(PROCESS_ZONE_OPTIONS)]
    if not zones:
        zones = ["Не указано"]

    problem_text = data.get("problem_text", "Не указано")
    cost_impact = data.get("cost_impact", "Не указано")
    tried_tools = data.get("tried_tools", "")
    revenue_tier = data.get("revenue_tier", "Не указан")
    call_consent = bool(data.get("call_consent", False))

    row_id = save_survey_response(
        user_id=user.id,
        username=user.username or "",
        full_name=user.full_name or "",
        process_zones=zones,
        problem_text=problem_text,
        cost_impact=cost_impact,
        tried_tools=tried_tools,
        revenue_tier=revenue_tier,
        call_consent=call_consent,
        contact=contact,
        source="bot",
    )

    await bot.send_message(
        chat_id=chat_id,
        text=BONUS_GUIDE_TEXT,
        reply_markup=get_bonus_kb(),
        parse_mode="HTML"
    )
    await send_bonus_materials(bot, chat_id)

    admin_id = get_admin_id()
    if admin_id:
        try:
            tg_handle = f"@{user.username}" if user.username else "без юзернейма"
            zones_str = ", ".join(html.escape(z) for z in zones)
            call_str = "✅ Да, готов на 15-мин созвон" if call_consent else "⏳ Пока только бонус"
            tried_str = html.escape(tried_tools) if tried_tools else "—"

            admin_text = (
                f"📋 <b>НОВЫЙ ОТВЕТ НА ОПРОС #{row_id} (PXL STUDIO)</b>\n\n"
                f"👤 <b>Респондент:</b> {html.escape(user.full_name or '')} ({tg_handle})\n"
                f"📞 <b>Контакт:</b> {html.escape(contact)}\n"
                f"🆔 <b>Telegram ID:</b> <code>{user.id}</code>\n"
                f"💰 <b>Оборот:</b> {html.escape(revenue_tier)}\n"
                f"📞 <b>Созвон:</b> {call_str}\n\n"
                f"📌 <b>Зоны проблем:</b> {zones_str}\n"
                f"💸 <b>Потери:</b> {html.escape(cost_impact)}\n"
                f"📝 <b>Суть задачи:</b> {html.escape(problem_text)}\n"
                f"🛠 <b>Что пробовали:</b> {tried_str}"
            )
            await bot.send_message(chat_id=admin_id, text=admin_text, parse_mode="HTML")
        except Exception as e:
            logger.error(f"Failed to alert admin about survey response #{row_id}: {e}")

@router.callback_query(SurveyStates.entering_contact, F.data == "survey_use_tg_username")
async def cb_survey_use_tg_username(call: CallbackQuery, state: FSMContext):
    username = call.from_user.username
    if not username:
        await call.answer("У вас не задан @username в Telegram, введите контакт вручную", show_alert=True)
        return
    await call.answer("Отправляем бонус...")
    await _finalize_survey(call.bot, call.message.chat.id, call.from_user, state, f"@{username}")

@router.message(SurveyStates.entering_contact)
async def msg_survey_contact(message: Message, state: FSMContext):
    contact = (message.text or "").strip()
    if len(contact) < 3:
        await message.answer(
            text="⚠️ Пожалуйста, укажите корректный контакт (@username, телефон или контакт в MAX):",
            reply_markup=get_survey_contact_kb(message.from_user.username),
            parse_mode="HTML"
        )
        return
    await _finalize_survey(message.bot, message.chat.id, message.from_user, state, contact)

# ─── АДМИН-ПАНЕЛЬ ОПРОСА И ВЫГРУЗКА В EXCEL ───

def _format_admin_stats_text() -> str:
    stats = get_survey_stats()
    total = stats["total"]
    if total == 0:
        return (
            "📊 <b>АДМИН-ПАНЕЛЬ ОПРОСА PXL STUDIO</b>\n\n"
            "Пока нет ни одного сохраненного ответа.\n"
            "Как только респонденты начнут проходить опрос в боте, здесь появится сводка и можно будет скачать единый Excel."
        )

    top_zones = "\n".join(
        f"• {html.escape(z)}: <b>{cnt}</b> ({round(cnt / total * 100, 1)}%)"
        for z, cnt in stats["zones"].most_common(6)
    )
    top_revs = "\n".join(
        f"• {html.escape(r)}: <b>{cnt}</b> ({round(cnt / total * 100, 1)}%)"
        for r, cnt in stats["revenues"].most_common(4)
    )
    top_costs = "\n".join(
        f"• {html.escape(c)}: <b>{cnt}</b> ({round(cnt / total * 100, 1)}%)"
        for c, cnt in stats["costs"].most_common(4)
    )

    return (
        "📊 <b>АДМИН-ПАНЕЛЬ ОПРОСА PXL STUDIO</b>\n\n"
        f"👥 <b>Всего респондентов:</b> {total}\n"
        f"📞 <b>Готовы на созвон:</b> {stats['call_yes']} ({stats['call_pct']}%)\n\n"
        f"📌 <b>Топ проблемных зон:</b>\n{top_zones}\n\n"
        f"💰 <b>По обороту:</b>\n{top_revs}\n\n"
        f"💸 <b>Оценка потерь:</b>\n{top_costs}\n\n"
        "👇 Нажмите кнопку ниже, чтобы скачать единый Excel-отчет (3 листа: Все респонденты, Сводка и статистика, Группировка по зонам):"
    )

@router.message(Command("admin"))
async def cmd_admin(message: Message):
    if not is_admin_user(message.from_user.id):
        await message.answer("⛔ Доступ только для администратора студии.")
        return
    await message.answer(
        text=_format_admin_stats_text(),
        reply_markup=get_admin_panel_kb(),
        parse_mode="HTML"
    )

@router.callback_query(F.data == "admin_survey_panel")
async def cb_admin_survey_panel(call: CallbackQuery):
    if not is_admin_user(call.from_user.id):
        await call.answer("⛔ Доступ только для администратора", show_alert=True)
        return
    await safe_send_or_edit(
        call,
        text=_format_admin_stats_text(),
        reply_markup=get_admin_panel_kb(),
        parse_mode="HTML"
    )
    await call.answer()

@router.callback_query(F.data == "admin_export_excel")
async def cb_admin_export_excel(call: CallbackQuery):
    if not is_admin_user(call.from_user.id):
        await call.answer("⛔ Доступ только для администратора", show_alert=True)
        return
    await call.answer("Формирую единый Excel-файл...")
    xlsx_path = None
    try:
        xlsx_path = export_survey_excel()
        stats = get_survey_stats()
        await call.message.answer_document(
            document=FSInputFile(xlsx_path),
            caption=(
                "📊 <b>Единый отчет по опросу Pxl Studio</b>\n"
                f"Респондентов: <b>{stats['total']}</b> | Готовы на созвон: <b>{stats['call_yes']}</b>\n"
                "Листы: «Все респонденты», «Сводка и статистика», «Группировка по зонам»."
            ),
            parse_mode="HTML"
        )
    except Exception as e:
        logger.error(f"Failed to export survey excel: {e}")
        await call.message.answer(f"❌ Ошибка при формировании Excel: {e}")
    finally:
        if xlsx_path and os.path.exists(xlsx_path):
            try:
                os.remove(xlsx_path)
            except Exception:
                pass
