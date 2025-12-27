import discord
import requests

# --- CẤU HÌNH ---
DISCORD_TOKEN = "token discord"
API_URL = "http://127.0.0.1:5000/predict"

# Khởi tạo Bot với quyền đọc tin nhắn
intents = discord.Intents.default()
intents.message_content = True
client = discord.Client(intents=intents)

@client.event
async def on_ready():
    print(f'✅ Bot {client.user} đã online trên Discord!')

@client.event
async def on_message(message):
    # Không để bot tự trả lời chính mình
    if message.author == client.user:
        return

    # Chỉ trả lời khi được tag hoặc nhắn trong kênh riêng (DM)
    if client.user.mentioned_in(message) or isinstance(message.channel, discord.DMChannel):
        user_input = message.content.replace(f'<@{client.user.id}>', '').strip()
        
        await message.channel.send("⏳ Đang phân tích...")
        
        try:
            # Gọi API Flask
            response = requests.post(API_URL, json={"message": user_input}, timeout=5)
            data = response.json()
            
            label = data['prediction']
            prob = float(data['probability']) * 100
            
            if label == 'Scam':
                msg = f"🚨 **CẢNH BÁO:** Phát hiện lừa đảo! (Độ tin cậy: {prob:.2f}%)"
                color = 0xFF0000 # Đỏ
            else:
                msg = f"✅ **AN TOÀN:** Tin nhắn hợp lệ. (Độ tin cậy: {prob:.2f}%)"
                color = 0x00FF00 # Xanh

            # Gửi Embed đẹp mắt (Tính năng xịn của Discord)
            embed = discord.Embed(title="JobGuard AI Result", description=msg, color=color)
            await message.channel.send(embed=embed)

        except:
            await message.channel.send("❌ Lỗi kết nối Server AI.")

client.run(DISCORD_TOKEN)
