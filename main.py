import discord
from discord.ext import commands
from flask import Flask
from threading import Thread
import os
from dotenv import load_dotenv

# --- ЗАГРУЗКА НАСТРОЕК ---
load_dotenv()

# --- БЛОК ОЖИВИТЕЛЯ (KEEP ALIVE) ---
app = Flask('')

@app.route('/')
def home():
    return "Senatric Bot is Running 24/7! 🚀"

def run():
    app.run(host='0.0.0.0', port=8080)

def keep_alive():
    t = Thread(target=run)
    t.daemon = True
    t.start()

# --- НАСТРОЙКА БОТА ---
intents = discord.Intents.default()
intents.message_content = True
intents.members = True

bot = commands.Bot(command_prefix='!', intents=intents)

@bot.event
async def on_ready():
    print(f'✅ Бот {bot.user} готов к работе!')
    await bot.change_presence(activity=discord.Streaming(
        name="Заходи на наш канал !🔥",
        url="https://www.youtube.com/@Brezzoy"
    ))

# --- КОМАНДЫ ---

@bot.command()
async def привет(ctx):
    await ctx.send(f'Привет, {ctx.author.mention}! Чем могу помочь? 👋')

@bot.command()
async def youtube(ctx):
    embed = discord.Embed(
        title="Наш YouTube канал: @Brezzoy",
        description="Подписывайся на канал! Мы стараемся ради тебя :)",
        color=0xff0000,
        url="https://www.youtube.com/@Brezzoy"
    )
    embed.add_field(name="Прямая ссылка:", value="[www.youtube.com/@Brezzoy](https://www.youtube.com/@Brezzoy)")
    await ctx.send(embed=embed)

@bot.command()
async def сервер(ctx):
    embed = discord.Embed(title=f"📊 Сервер: {ctx.guild.name}", color=0x3498db)
    embed.add_field(name="Участников:", value=ctx.guild.member_count, inline=True)
    embed.add_field(name="Создан:", value=ctx.guild.created_at.strftime("%d.%m.%Y"), inline=True)
    if ctx.guild.icon:
        embed.set_thumbnail(url=ctx.guild.icon.url)
    await ctx.send(embed=embed)

@bot.command()
@commands.has_permissions(manage_messages=True)
async def clear(ctx, amount: int):
    await ctx.channel.purge(limit=amount + 1)
    await ctx.send(f"🧹 Удалено {amount} сообщений.", delete_after=5)

# --- КОМАНДЫ МОДЕРАЦИИ ---

@bot.command()
@commands.has_permissions(kick_members=True)
async def kick(ctx, member: discord.Member, *, reason="Нарушение правил"):
    await member.kick(reason=reason)
    await ctx.send(f"👢 {member.mention} был кикнут. Причина: {reason}")
    log_channel = discord.utils.get(ctx.guild.channels, name="логи")
    if log_channel:
        log_embed = discord.Embed(title="👢 Участник кикнут", color=0xffa500)
        log_embed.add_field(name="Нарушитель:", value=f"{member.name} ({member.id})", inline=False)
        log_embed.add_field(name="Модератор:", value=ctx.author.name, inline=True)
        log_embed.add_field(name="Причина:", value=reason, inline=True)
        await log_channel.send(embed=log_embed)

@bot.command()
@commands.has_permissions(ban_members=True)
async def ban(ctx, member: discord.Member, *, reason="Нарушение правил"):
    await member.ban(reason=reason)
    await ctx.send(f"🔨 {member.mention} забанен. Причина: {reason}")
    log_channel = discord.utils.get(ctx.guild.channels, name="логи")
    if log_channel:
        log_embed = discord.Embed(title="🔨 Участник забанен", color=0xff0000)
        log_embed.add_field(name="Нарушитель:", value=f"{member.name} ({member.id})", inline=False)
        log_embed.add_field(name="Модератор:", value=ctx.author.name, inline=True)
        log_embed.add_field(name="Причина:", value=reason, inline=True)
        await log_channel.send(embed=log_embed)

# --- ЗАПУСК ---
keep_alive()  # Запускаем Flask ДО бота

token = os.getenv("TOKEN")
if token:
    bot.run(token)
else:
    print("ОШИБКА: Токен не найден! Проверь вкладку Secrets в Replit.")
