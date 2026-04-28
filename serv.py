import discord
from discord.ext import commands
import os
import datetime
import aiohttp # ต้องใช้สำหรับโหลดไฟล์

intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix="!", intents=intents)

@bot.command()
async def archive_full(ctx):
    base_dir = "archives"
    media_dir = f"{base_dir}/media_{ctx.channel.name}_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}"
    os.makedirs(media_dir, exist_ok=True)
    
    await ctx.send(f"Archiving Server... This may take a while for large channels. Please wait...")

    timestamp_str = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    log_file_path = f"{base_dir}/archive_{ctx.channel.name}_{timestamp_str}.txt"
    
    count = 0
    media_count = 0

    async with aiohttp.ClientSession() as session:
        with open(log_file_path, "w", encoding="utf-8") as f:
            f.write(f"--- FULL MEDIA ARCHIVE OF #{ctx.channel.name} ---\n\n")

            async for message in ctx.channel.history(limit=None, oldest_first=True):
                msg_time = message.created_at.strftime("%Y-%m-%d %H:%M:%S")
                author = message.author.name
                content = message.clean_content
                
                log_entry = f"[{msg_time}] {author}: {content}"

                if message.attachments:
                    for attachment in message.attachments:
                        safe_filename = f"{msg_time.replace(':', '-')}_{attachment.filename}"
                        file_save_path = os.path.join(media_dir, safe_filename)

                        try:
                            async with session.get(attachment.url) as resp:
                                if resp.status == 200:
                                    with open(file_save_path, 'wb') as fd:
                                        fd.write(await resp.read())
                                    log_entry += f" [Media Saved: {safe_filename}]"
                                    media_count += 1
                        except Exception as e:
                            log_entry += f" [Error saving media: {e}]"

                f.write(log_entry + "\n")
                count += 1
                
                if count % 100 == 0:
                    print(f"Processed {count} messages... (Saved {media_count} files)")

    await ctx.send(f"done!\n- Total messages: `{count}`\n- Media files saved: `{media_count}`\n- Saved at: `{media_dir}`")

bot.run('YOUR_BOT_TOKEN')