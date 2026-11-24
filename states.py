# -*- coding: utf-8 -*-
from aiogram.fsm.state import State, StatesGroup

class CalculatorStates(StatesGroup):
    choosing_product = State()
    choosing_integration = State()
    choosing_payment = State()
    choosing_addon = State()
    entering_contact = State()

class OrderStates(StatesGroup):
    entering_details = State()
    entering_contact = State()

class AuditStates(StatesGroup):
    entering_contact = State()
