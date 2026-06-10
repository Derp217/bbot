import discord
from discord.ext import commands
import yt_dlp
import os
import asyncio

# Setup Hak Akses (Intents)
intents = discord.Intents.default()
intents.message_content = True
intents.voice_states = True

bot = commands.Bot(command_prefix="!", intents=intents)

# Konfigurasi yt-dlp untuk streaming audio
ytdl_format_options = {
    'format': 'bestaudio/best',
    'restrictfilenames': True,
    'noplaylist': True,
    'nocheckcertificate': True,
    'ignoreerrors': False,
    'logtostderr': False,
    'quiet': True,
    'no_warnings': True,
    'default_search': 'auto',
    'source_address': '0.0.0.0',
}

# Konfigurasi FFmpeg agar koneksi streaming tidak mudah putus
ffmpeg_options = {
    'before_options': '-reconnect 1 -reconnect_streamed 1 -reconnect_delay_max 5',
    'options': '-vn',
}

ytdl = yt_dlp.YoutubeDL(ytdl_format_options)

class YTDLSource(discord.PCMVolumeTransformer):
    def __init__(self, source, *, data, volume=0.5):
        super().__init__(source, volume)
        self.data = data
        self.title = data.get('title')
        self.url = data.get('url')

    @classmethod
    async def from_url(cls, url, *, loop=None, stream=False):
        loop = loop or asyncio.get_event_loop()
        data = await loop.run_in_executor(None, lambda: ytdl.extract_info(url, download=not stream))
        if 'entries' in data:
            data = data['entries'][0]
        filename = data['url'] if stream else ytdl.prepare_filename(data)
        return cls(discord.FFmpegPCMAudio(filename, **ffmpeg_options), data=data)

@bot.event
async def on_ready():
    print(f'⚡ Bot {bot.user.name} sudah online dan siap memutar musik!')

@bot.command(name='join')
async def join(ctx):
    if not ctx.author.voice:
        await ctx.send("❌ Kamu harus bergabung ke voice channel terlebih dahulu!")
        return
    channel = ctx.author.voice.channel
    if ctx.voice_client:
        await ctx.voice_client.move_to(channel)
    else:
        await channel.connect()
    await ctx.send(f"🔊 Joined **{channel.name}**. Aku akan stand-by di sini terus!")

@bot.command(name='play')
async def play(ctx, *, search: str):
    if not ctx.voice_client:
        await ctx.invoke(join)
    
    async with ctx.typing():
        try:
            player = await YTDLSource.from_url(search, loop=bot.loop, stream=True)
            ctx.voice_client.play(player, after=lambda e: print(f'Player error: {e}') if e else None)
            await ctx.send(f'🎵 **Memutar:** {player.title}')
        except Exception as e:
            await ctx.send(f"❌ Terjadi kesalahan saat mencari lagu: {e}")

@bot.command(name='stop')
async def stop(ctx):
    if ctx.voice_client:
        await ctx.voice_client.disconnect()
        await ctx.send("👋 Bye! Aku keluar dari voice channel.")
    else:
        await ctx.send("🤖 Aku lagi nggak ada di voice channel mana pun.")
