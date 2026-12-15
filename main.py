
import discord
from discord.ext import commands

# ВСТАВЬ СЮДА ТОКЕН БОТА
TOKEN = "3a6c1294a599f38b4264d5f0be3643a2d38bc2da4137f7eea848951acb3022fc"

intents = discord.Intents.default()
intents.members = True

bot = commands.Bot(command_prefix="!", intents=intents)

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
    ("Уведомления", 0x808080),
]

CATEGORIES = {
    "01・ИНФОРМАЦИЯ": [
        "📢・объявления",
        "📜・устав-семьи",
        "👥・состав-семьи",
        "🏆・достижения",
        "📅・календарь",
    ],
    "02・НАВИГАЦИЯ": [
        "👋・приветствие",
        "📋・как-вступить",
        "🎫・подача-заявки",
        "❓・вопросы",
    ],
    "03・ОБЩЕНИЕ": [
        "💬・общий-чат",
        "🗣・флудилка",
        "📸・медиа",
        "🎮・игровой-чат",
        "🤖・команды-ботов",
    ],
    "04・ДЕЯТЕЛЬНОСТЬ": [
        "📝・сдача-отчётов",
        "📊・статистика",
        "🎯・задания",
        "🏅・награды",
        "⚠️・нарушения",
    ],
    "05・МЕРОПРИЯТИЯ": [
        "🎉・анонсы",
        "🏁・результаты",
        "📷・фото",
    ],
    "06・ГОЛОСОВЫЕ": [
        "🔊・Общий",
        "🎮・Игровой 1",
        "🎮・Игровой 2",
        "🎯・Мероприятия",
        "💤・AFK",
    ],
}

PRIVATE_CATEGORIES = {
    "07・РУКОВОДСТВО": [
        "👑・совет-семьи",
        "📂・рассмотрение-заявок",
        "📑・отчёты-руководства",
        "⚖️・разбор-ситуаций",
        "📌・планы-и-решения",
    ],
    "08・АДМИНИСТРАЦИЯ": [
        "🛡・административный-чат",
        "📋・журнал-действий",
        "🤖・логи-ботов",
    ],
}


@bot.event
async def on_ready():
    print(f"Бот запущен: {bot.user}")
    try:
        await bot.tree.sync()
        print("Slash-команды синхронизированы")
    except Exception as error:
        print(error)


@bot.tree.command(
    name="setup",
    description="Создать оформление сервера Браговы"
)
@app_commands_allowed = False
async def setup(interaction: discord.Interaction):
    if not interaction.user.guild_permissions.administrator:
        await interaction.response.send_message(
            "У тебя нет прав администратора.",
            ephemeral=True
        )
        return

    await interaction.response.defer(ephemeral=True)

    guild = interaction.guild

    # Создание ролей
    for name, color in ROLES:
        role = discord.utils.get(guild.roles, name=name)
        if role is None:
            await guild.create_role(
                name=name,
                color=discord.Color(color),
                reason="Настройка семьи Браговы"
            )

    # Создание обычных категорий
    for category_name, channels in CATEGORIES.items():
        category = discord.utils.get(
            guild.categories,
            name=category_name
        )

        if category is None:
            category = await guild.create_category(category_name)

        for channel_name in channels:
            existing = discord.utils.get(
                guild.channels,
                name=channel_name
            )

            if existing is None:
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

    # Закрытые категории
    for category_name, channels in PRIVATE_CATEGORIES.items():
        overwrites = {
            guild.default_role: discord.PermissionOverwrite(
                view_channel=False
            ),
            guild.me: discord.PermissionOverwrite(
                view_channel=True,
                manage_channels=True,
                send_messages=True
            )
        }

        for role_name in [
            "Основатель",
            "Заместитель",
            "Верховный состав",
            "Управляющий"
        ]:
            role = discord.utils.get(guild.roles, name=role_name)
            if role:
                overwrites[role] = discord.PermissionOverwrite(
                    view_channel=True
                )

        category = discord.utils.get(
            guild.categories,
            name=category_name
        )

        if category is None:
            category = await guild.create_category(
                category_name,
                overwrites=overwrites
            )
        else:
            await category.edit(overwrites=overwrites)

        for channel_name in channels:
            existing = discord.utils.get(
                guild.channels,
                name=channel_name
            )

            if existing is None:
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

    # Приветствие
    welcome = discord.utils.get(
        guild.text_channels,
        name="👋・приветствие"
    )

    if welcome and len(welcome.messages) == 0:
        embed = discord.Embed(
            title="Добро пожаловать в семью Браговы!",
            description=(
                "Сила в единстве.\n\n"
                "Здесь начинается история нашей семьи.\n"
                "Ознакомься с уставом и подай заявку."
            ),
            color=0x8B5CF6
        )
        await welcome.send(embed=embed)

    await interaction.followup.send(
        "Оформление семьи Браговы создано!",
        ephemeral=True
    )


bot.run(TOKEN)
