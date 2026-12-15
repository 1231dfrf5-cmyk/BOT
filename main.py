import discord
from discord import app_commands
from discord.ext import commands

# Токен бота
TOKEN = "MTU4MjQ0NTY5ODYwMTcyMjAwNw.GUeoOY.AN12CNPVEehJxrn7oCe5jKGNKrD1gjVypSybKg"

# Настройки бота
intents = discord.Intents.default()

bot = commands.Bot(
    command_prefix="!",
    intents=intents
)

# Роли семьи
ROLES = [
    ("Основатель", 0x8B5CF6),
    ("Заместитель", 0x7C3AED),
    ("Верховный состав", 0x6D28D9),
    ("Управляющий", 0x5B21B6),
    ("Старший состав", 0x9333EA),
    ("Младший состав", 0xA855F7),
    ("Ветеран", 0xC084FC),
    ("Боец семьи", 0xD8B4FE),
    ("Новичок", 0xE9D5FF),
    ("Уведомления", 0x808080)
]

# Обычные категории
CATEGORIES = {
    "01・ИНФОРМАЦИЯ": [
        "📢・объявления",
        "📜・устав-семьи",
        "👥・состав-семьи",
        "🏆・достижения",
        "📅・календарь"
    ],

    "02・НАВИГАЦИЯ": [
        "👋・приветствие",
        "📋・как-вступить",
        "🎫・подача-заявки",
        "❓・вопросы"
    ],

    "03・ОБЩЕНИЕ": [
        "💬・общий-чат",
        "🗣・флудилка",
        "📸・медиа",
        "🎮・игровой-чат",
        "🤖・команды-ботов"
    ],

    "04・ДЕЯТЕЛЬНОСТЬ": [
        "📝・сдача-отчётов",
        "📊・статистика",
        "🎯・задания",
        "🏅・награды",
        "⚠️・нарушения"
    ],

    "05・МЕРОПРИЯТИЯ": [
        "🎉・анонсы",
        "🏁・результаты",
        "📷・фото"
    ],

    "06・ГОЛОСОВЫЕ": [
        "🔊・Общий",
        "🎮・Игровой 1",
        "🎮・Игровой 2",
        "🎯・Мероприятия",
        "💤・AFK"
    ]
}

# Закрытые категории
PRIVATE_CATEGORIES = {
    "07・РУКОВОДСТВО": [
        "👑・совет-семьи",
        "📂・рассмотрение-заявок",
        "📑・отчёты-руководства",
        "⚖️・разбор-ситуаций",
        "📌・планы-и-решения",
        "🔊・Совещание"
    ],

    "08・АДМИНИСТРАЦИЯ": [
        "🛡・административный-чат",
        "📋・журнал-действий",
        "🤖・логи-ботов"
    ]
}


def norm(name: str) -> str:
    """Приводит имя к виду, в котором его можно сравнивать.
    Discord убирает невидимый символ \\ufe0f из эмодзи
    и приводит имена текстовых каналов к нижнему регистру."""
    return name.replace("\ufe0f", "").replace(" ", "-").lower()


def find_channel(category: discord.CategoryChannel, name: str):
    """Ищет канал с таким именем внутри конкретной категории."""
    target = norm(name)
    return discord.utils.find(
        lambda c: norm(c.name) == target,
        category.channels
    )


def find_category(guild: discord.Guild, name: str):
    """Ищет категорию по имени (без учёта регистра)."""
    target = norm(name)
    return discord.utils.find(
        lambda c: norm(c.name) == target,
        guild.categories
    )


@bot.event
async def setup_hook():
    # Синхронизация слэш-команд один раз при запуске
    try:
        synced = await bot.tree.sync()
        print(f"Синхронизировано команд: {len(synced)}")
    except Exception as error:
        print(f"Ошибка синхронизации: {error}")


@bot.event
async def on_ready():
    print(f"Бот запущен: {bot.user}")


@bot.tree.command(
    name="setup",
    description="Создать оформление сервера семьи Браговы"
)
@app_commands.guild_only()
async def setup(interaction: discord.Interaction):

    if not interaction.user.guild_permissions.administrator:
        await interaction.response.send_message(
            "У тебя нет прав администратора.",
            ephemeral=True
        )
        return

    await interaction.response.defer(ephemeral=True)

    guild = interaction.guild

    try:
        # 1. СОЗДАНИЕ РОЛЕЙ

        for role_name, color in ROLES:

            existing_role = discord.utils.get(
                guild.roles,
                name=role_name
            )

            if existing_role is None:
                await guild.create_role(
                    name=role_name,
                    color=discord.Color(color),
                    reason="Создание ролей семьи Браговы"
                )

        # 2. СОЗДАНИЕ ОБЫЧНЫХ КАТЕГОРИЙ

        for category_name, channels in CATEGORIES.items():

            category = find_category(guild, category_name)

            if category is None:
                category = await guild.create_category(
                    category_name
                )

            for channel_name in channels:

                if find_channel(category, channel_name) is not None:
                    continue

                if category_name == "06・ГОЛОСОВЫЕ":
                    await guild.create_voice_channel(
                        channel_name,
                        category=category
                    )
                else:
                    await guild.create_text_channel(
                        channel_name,
                        category=category
                    )

        # 3. СОЗДАНИЕ ЗАКРЫТЫХ КАТЕГОРИЙ

        for category_name, channels in PRIVATE_CATEGORIES.items():

            overwrites = {
                guild.default_role:
                    discord.PermissionOverwrite(
                        view_channel=False
                    )
            }

            # Доступ бота
            bot_member = guild.me

            if bot_member:
                overwrites[bot_member] = (
                    discord.PermissionOverwrite(
                        view_channel=True,
                        manage_channels=True,
                        send_messages=True,
                        read_message_history=True
                    )
                )

            # Доступ руководства
            allowed_roles = [
                "Основатель",
                "Заместитель",
                "Верховный состав",
                "Управляющий"
            ]

            for role_name in allowed_roles:

                role = discord.utils.get(
                    guild.roles,
                    name=role_name
                )

                if role:
                    overwrites[role] = (
                        discord.PermissionOverwrite(
                            view_channel=True,
                            send_messages=True,
                            read_message_history=True
                        )
                    )

            category = find_category(guild, category_name)

            if category is None:
                category = await guild.create_category(
                    category_name,
                    overwrites=overwrites
                )
            else:
                await category.edit(
                    overwrites=overwrites
                )

            for channel_name in channels:

                if find_channel(category, channel_name) is not None:
                    continue

                if "Совещание" in channel_name:
                    await guild.create_voice_channel(
                        channel_name,
                        category=category
                    )
                else:
                    await guild.create_text_channel(
                        channel_name,
                        category=category
                    )

        # 4. ПРИВЕТСТВИЕ

        welcome = discord.utils.find(
            lambda c: norm(c.name) == norm("👋・приветствие"),
            guild.text_channels
        )

        if welcome:

            has_messages = False

            async for message in welcome.history(limit=1):
                has_messages = True
                break

            if not has_messages:

                embed = discord.Embed(
                    title="Добро пожаловать в семью Браговы!",
                    description=(
                        "Сила в единстве.\n\n"
                        "Здесь начинается история нашей семьи.\n\n"
                        "Ознакомься с уставом семьи "
                        "и подай заявку на вступление."
                    ),
                    color=discord.Color(0x8B5CF6)
                )

                embed.set_footer(
                    text="Браговы • Семья"
                )

                await welcome.send(embed=embed)

        await interaction.followup.send(
            "✅ Оформление сервера Браговы успешно создано!",
            ephemeral=True
        )

        print(f"Настройка завершена: {guild.name}")

    except discord.Forbidden:
        await interaction.followup.send(
            "❌ Недостаточно прав. Проверь права бота.",
            ephemeral=True
        )

    except Exception as error:
        print(f"Ошибка настройки: {error}")

        await interaction.followup.send(
            f"❌ Произошла ошибка: {str(error)[:1500]}",
            ephemeral=True
        )


# ЗАПУСК
if not TOKEN:
    raise RuntimeError("Не указан токен Discord-бота!")

bot.run(TOKEN)
