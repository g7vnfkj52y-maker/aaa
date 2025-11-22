import pandas as pd
import os
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, MessageHandler, filters, ContextTypes

USER_ID = 934459014
BYN_FILE = 'byn.csv'
USD_FILE = 'usd.csv'


# Инициализация файлов если их нет
def init_files():
    if not os.path.exists(BYN_FILE):
        byn_columns = [
            'здоровье', 'еда обычная', 'перекусы в универе', 'кафе',
            'развлечения', 'приятные мелочи и не только', 'проездной',
            'спотик', 'деньги на интернет', 'деньги на телефон',
            'коммуналка', 'быт'
        ]
        pd.DataFrame({col: [0.0] for col in byn_columns}).to_csv(BYN_FILE, index=False)

    if not os.path.exists(USD_FILE):
        usd_columns = ['на квартиру', 'на отдых']
        pd.DataFrame({col: [0.0] for col in usd_columns}).to_csv(USD_FILE, index=False)


init_files()


# Функции для работы с финансами
def add_byn(byn, df):
    byn /= 0.8
    df['здоровье'] += byn * 0.065
    df['еда обычная'] += byn * 0.23
    df['перекусы в универе'] += byn * 0.07
    df['кафе'] += byn * 0.08
    df['развлечения'] += byn * 0.03
    df['приятные мелочи и не только'] += byn * 0.085
    df['проездной'] += byn * 0.09
    df['спотик'] += byn * 0.015
    df['деньги на интернет'] += byn * 0.015
    df['деньги на телефон'] += byn * 0.04
    df['коммуналка'] += byn * 0.05
    df['быт'] += byn * 0.03


def add_usd(usd, df):
    df['на квартиру'] += usd * 0.75
    df['на отдых'] += usd * 0.25


# Проверка пользователя
def auth(func):
    async def wrapper(update: Update, context: ContextTypes.DEFAULT_TYPE):
        if update.effective_user.id != USER_ID:
            await update.message.reply_text("Доступ запрещен")
            return
        return await func(update, context)

    return wrapper


# Клавиатуры
def main_keyboard():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("BYN", callback_data='currency_byn'),
         InlineKeyboardButton("USD", callback_data='currency_usd')]
    ])


def currency_keyboard(currency):
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("Баланс", callback_data=f'balance_{currency}')],
        [InlineKeyboardButton("Редактировать", callback_data=f'edit_{currency}')],
        [InlineKeyboardButton("Добавить средства", callback_data=f'add_{currency}')],
        [InlineKeyboardButton("Назад", callback_data='back_main')]
    ])


def categories_keyboard(currency, action):
    df = pd.read_csv(BYN_FILE if currency == 'byn' else USD_FILE)
    keyboard = []
    for column in df.columns:
        keyboard.append([InlineKeyboardButton(column, callback_data=f'{action}_{currency}_{column}')])
    keyboard.append([InlineKeyboardButton("Назад", callback_data=f'back_currency_{currency}')])
    return InlineKeyboardMarkup(keyboard)


# Обработчики команд
@auth
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Выберите валюту:",
        reply_markup=main_keyboard()
    )


# Обработчики колбэков
async def handle_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    data = query.data.split('_')

    if data[0] == 'currency':
        await query.edit_message_text(
            f"Опции для {data[1].upper()}:",
            reply_markup=currency_keyboard(data[1])
        )

    elif data[0] == 'balance':
        df = pd.read_csv(BYN_FILE if data[1] == 'byn' else USD_FILE)
        total = df.sum(axis=1).iloc[0]
        response = f"Баланс {data[1].upper()}:\n"
        for col, val in df.iloc[0].items():
            response += f"{col}: {val:.2f}\n"
        response += f"\nИтого: {total:.2f}"
        await query.edit_message_text(response, reply_markup=currency_keyboard(data[1]))

    elif data[0] == 'edit':
        await query.edit_message_text(
            "Выберите категорию:",
            reply_markup=categories_keyboard(data[1], 'subtract')
        )

    elif data[0] == 'add':
        context.user_data['action'] = 'add'
        context.user_data['currency'] = data[1]
        await query.edit_message_text(f"Введите сумму для добавления в {data[1].upper()}:")

    elif data[0] == 'subtract':
        context.user_data['action'] = 'subtract'
        context.user_data['currency'] = data[1]
        context.user_data['category'] = '_'.join(data[2:])
        await query.edit_message_text(f"Введите сумму для вычитания из {data[2]}:")

    elif data[0] == 'back':
        if data[1] == 'main':
            await query.edit_message_text("Выберите валюту:", reply_markup=main_keyboard())
        elif data[1] == 'currency':
            await query.edit_message_text(f"Опции для {data[2].upper()}:", reply_markup=currency_keyboard(data[2]))


# Обработчик сообщений
async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != USER_ID:
        return

    user_data = context.user_data
    try:
        amount = float(update.message.text)
        currency = user_data['currency']

        if user_data['action'] == 'add':
            df = pd.read_csv(BYN_FILE if currency == 'byn' else USD_FILE)
            if currency == 'byn':
                add_byn(amount, df)
            else:
                add_usd(amount, df)
            df.to_csv(BYN_FILE if currency == 'byn' else USD_FILE, index=False)
            await update.message.reply_text("Средства добавлены!", reply_markup=currency_keyboard(currency))

        elif user_data['action'] == 'subtract':
            df = pd.read_csv(BYN_FILE if currency == 'byn' else USD_FILE)
            category = user_data['category']
            df[category] -= amount
            df.to_csv(BYN_FILE if currency == 'byn' else USD_FILE, index=False)
            await update.message.reply_text("Сумма вычтена!", reply_markup=currency_keyboard(currency))

    except ValueError:
        await update.message.reply_text("Ошибка: введите число")
    except Exception as e:
        await update.message.reply_text(f"Ошибка: {str(e)}")


def main():
    application = Application.builder().token(os.environ.get('TELEGRAM_BOT_TOKEN')).build()

    application.add_handler(CommandHandler("start", start))
    application.add_handler(CallbackQueryHandler(handle_callback))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    application.run_polling()


if __name__ == '__main__':
    main()