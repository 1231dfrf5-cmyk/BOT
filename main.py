import os
import discord
from discord import app_commands
from discord.ext import commands
from dotenv import load_dotenv

load_dotenv()
TOKEN = 3a6c1294a599f38b4264d5f0be3643a2d38bc2da4137f7eea848951acb3022fc

if not TOKEN:
    raise RuntimeError("Не найден DISCORD_BOT_TOKEN в файле .env")

intents = discord.Intents.default()
bot = commands.Bot(command_prefix="!", intents=intents)

ROLE_DATA = [
    ("👑 Основатель", 0xD8B4FE),
    ("💎 Заместитель", 0xA970E8),
    ("🛡 Верховный состав", 0x8546C8),
    ("⚜️ Управляющий", 0x7542AA),
    ("📋 Старший состав", 0x643B91),
    ("🎖 Младший состав", 0x563477),
    ("💜 Ветеран", 0xAA83CE),
    ("✦ Боец семьи", 0xC4B5FD),
    ("🆕 Новичок", 0xA1A1AA),
    ("🔔 Уведомления", 0x8B8B96),
]

# channel type: text or voice
CATEGORY_DATA = [
    ("01・ИНФОРМАЦИЯ", [
        ("📢・объявления", "text"),
        ("📜・устав-семьи", "text"),
        ("👥・состав-семьи", "text"),
        ("🏆・достижения", "text"),
        ("📅・календарь", "text"),
    ], "public"),
    ("02・НАВИГАЦИЯ", [
        ("👋・приветствие", "text"),
        ("📋・как-вступить", "text"),
        ("🎫・подача-заявки", "text"),
        ("❓・вопросы", "text"),
    ], "public"),
    ("03・ОБЩЕНИЕ", [
        ("💬・общий-чат", "text"),
        ("🗣・флудилка", "text"),
        ("📸・медиа", "text"),
        ("🎮・игровой-чат", "text"),
        ("🤖・команды-ботов", "text"),
    ], "public"),
    ("04・ДЕЯТЕЛЬНОСТЬ", [
        ("📝・сдача-отчётов", "text"),
        ("📊・статистика", "text"),
        ("🎯・задания", "text"),
        ("🏅・награды", "text"),
        ("⚠️・нарушения", "text"),
    ], "public"),
    ("05・МЕРОПРИЯТИЯ", [
        ("🎉・анонсы", "text"),
        ("🏁・результаты", "text"),
        ("📷・фото", "text"),
    ], "public"),
    ("06・ГОЛОСОВЫЕ", [
        ("🔊・Общий", "voice"),
        ("🎮・Игровой 1", "voice"),
        ("🎮・Игровой 2", "voice"),
        ("🎯・Мероприятия", "voice"),
        ("💤・AFK", "voice"),
    ], "public"),
    ("07・РУКОВОДСТВО", [
        ("👑・совет-семьи", "text"),
        ("📂・рассмотрение-заявок", "text"),
        ("📑・отчёты-руководства", "text"),
        ("⚖️・разбор-ситуаций", "text"),
        ("📌・планы-и-решения", "text"),
        ("🔊・Совещание", "voice"),
    ], "leadership"),
    ("08・АДМИНИСТРАЦИЯ", [
        ("🛡・административный-чат", "text"),
        ("📋・журнал-действий", "text"),
        ("🤖・логи-ботов", "text"),
    ], "admin"),
]

def find_role(guild, name):
    return discord.utils.get(guild.roles, name=name)

def find_category(guild, name):
    return discord.utils.get(guild.categories, name=name)

def find_channel(category, name):
    return discord.utils.get(category.channels, name=name)

@bot.event
async def on_ready():
    try:
        synced = await bot.tree.sync()
        print(f"Вошёл как {bot.user}. Команд синхронизировано: {len(synced)}")
    except Exception as exc:
        print(f"Ошибка синхронизации команд: {exc}")

@bot.tree.command(name="setup", description="Создать структуру Discord-сервера семьи Браговы")
@app_commands.checks.has_permissions(administrator=True)
async def setup(interaction: discord.Interaction):
    guild = interaction.guild
    if guild is None:
        await interaction.response.send_message("Команда доступна только на сервере.", ephemeral=True)
        return

    me = guild.me
    if me is None or not me.guild_permissions.manage_channels or not me.guild_permissions.manage_roles:
        await interaction.response.send_message(
            "Боту нужны разрешения «Управление каналами» и «Управление ролями». "
            "Проверь также, чтобы роль бота находилась выше создаваемых ролей.",
            ephemeral=True
        )
        return

    await interaction.response.defer(ephemeral=True, thinking=True)

    created_roles = 0
    created_categories = 0
    created_channels = 0

    # Roles are created without Administrator or other elevated permissions.
    role_map = {}
    for name, color in ROLE_DATA:
        role = find_role(guild, name)
        if role is None:
            role = await guild.create_role(
                name=name,
                colour=discord.Colour(color),
                permissions=discord.Permissions.none(),
                mentionable=False,
                reason="BRAGOVY SETUP"
            )
            created_roles += 1
        role_map[name] = role

    everyone = guild.default_role
    leadership_names = [
        "👑 Основатель", "💎 Заместитель", "🛡 Верховный состав",
        "⚜️ Управляющий", "📋 Старший состав"
    ]
    admin_names = ["👑 Основатель", "💎 Заместитель"]

    leadership_roles = [role_map[n] for n in leadership_names]
    admin_roles = [role_map[n] for n in admin_names]

    for cat_name, channels, access in CATEGORY_DATA:
        category = find_category(guild, cat_name)

        overwrites = {}
        if access in ("leadership", "admin"):
            overwrites[everyone] = discord.PermissionOverwrite(view_channel=False)
            allowed_roles = leadership_roles if access == "leadership" else admin_roles
            for role in allowed_roles:
                overwrites[role] = discord.PermissionOverwrite(
                    view_channel=True,
                    send_messages=True,
                    read_message_history=True,
                    connect=True,
                    speak=True
                )
            # Keep the bot able to manage its own private categories.
            overwrites[me] = discord.PermissionOverwrite(
                view_channel=True,
                send_messages=True,
                read_message_history=True,
                connect=True,
                speak=True
            )

        if category is None:
            category = await guild.create_category(
                cat_name,
                overwrites=overwrites,
                reason="BRAGOVY SETUP"
            )
            created_categories += 1
        elif access in ("leadership", "admin"):
            await category.edit(overwrites=overwrites, reason="BRAGOVY SETUP access configuration")

        for channel_name, kind in channels:
            existing = find_channel(category, channel_name)
            if existing is not None:
                continue

            if kind == "text":
                await guild.create_text_channel(
                    channel_name, category=category, reason="BRAGOVY SETUP"
                )
            else:
                await guild.create_voice_channel(
                    channel_name, category=category, reason="BRAGOVY SETUP"
                )
            created_channels += 1

    # Add a starter post only if the channel is empty.
    welcome_category = find_category(guild, "02・НАВИГАЦИЯ")
    if welcome_category:
        welcome_channel = find_channel(welcome_category, "👋・приветствие")
        if welcome_channel:
            async for _ in welcome_channel.history(limit=1):
                break
            else:
                embed = discord.Embed(
                    title="ДОБРО ПОЖАЛОВАТЬ В БРАГОВЫ!",
                    description=(
                        "Рады видеть тебя среди нас!\n\n"
                        "**Для начала:**\n"
                        "1. Ознакомься с уставом семьи.\n"
                        "2. Посмотри список состава.\n"
                        "3. Познакомься с участниками.\n"
                        "4. Следи за объявлениями.\n\n"
                        "**Сила в единстве.**"
                    ),
                    colour=discord.Colour(0x8546C8)
                )
                embed.set_footer(text="BRAGOVY FAMILY • MAJESTIC RP")
                await welcome_channel.send(embed=embed)

    await interaction.followup.send(
        "✅ **Настройка «Браговы» завершена.**\n"
        f"Создано ролей: **{created_roles}**\n"
        f"Создано категорий: **{created_categories}**\n"
        f"Создано каналов: **{created_channels}**\n\n"
        "Проверь порядок ролей в настройках сервера. "
        "Бот не назначает роли участникам автоматически и не выдаёт права администратора.",
        ephemeral=True
    )

@setup.error
async def setup_error(interaction: discord.Interaction, error):
    if isinstance(error, app_commands.MissingPermissions):
        message = "Запустить настройку может только администратор сервера."
    else:
        message = f"Не удалось выполнить настройку: {error}"
    if interaction.response.is_done():
        await interaction.followup.send(message, ephemeral=True)
    else:
        await interaction.response.send_message(message, ephemeral=True)

bot.run(TOKEN)
