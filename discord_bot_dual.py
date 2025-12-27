import discord
import requests
import asyncio

# --- CẤU HÌNH ---
DISCORD_TOKEN = "token discord"
TFIDF_API_URL = "http://127.0.0.1:5000/predict"      # TF-IDF Model
FASTTEXT_API_URL = "http://127.0.0.1:5001/predict"   # FastText Model

# Khởi tạo Bot
intents = discord.Intents.default()
intents.message_content = True
client = discord.Client(intents=intents)

@client.event
async def on_ready():
    print(f'✅ Bot {client.user} đã online!')
    print(f'📊 Hỗ trợ so sánh TF-IDF vs FastText')
    print(f'💡 Tag bot hoặc nhắn DM để kiểm tra tin nhắn')

@client.event
async def on_message(message):
    # Không trả lời chính mình
    if message.author == client.user:
        return
    
    # Chỉ trả lời khi được tag hoặc DM
    if client.user.mentioned_in(message) or isinstance(message.channel, discord.DMChannel):
        user_input = message.content.replace(f'<@{client.user.id}>', '').strip()
        
        if not user_input:
            await message.channel.send("⚠️ Vui lòng nhập nội dung cần kiểm tra!")
            return
        
        # Gửi thông báo đang xử lý
        status_msg = await message.channel.send("⏳ Đang phân tích với **TF-IDF** và **FastText**...")
        
        try:
            # Gọi cả 2 APIs đồng thời
            tfidf_task = asyncio.to_thread(
                requests.post, TFIDF_API_URL, 
                json={"message": user_input}, 
                timeout=10
            )
            
            fasttext_task = asyncio.to_thread(
                requests.post, FASTTEXT_API_URL, 
                json={"message": user_input}, 
                timeout=10
            )
            
            # Đợi cả 2 kết quả
            results = await asyncio.gather(tfidf_task, fasttext_task, return_exceptions=True)
            tfidf_response, fasttext_response = results
            
            # Parse kết quả TF-IDF
            tfidf_success = False
            if not isinstance(tfidf_response, Exception):
                try:
                    tfidf_data = tfidf_response.json()
                    tfidf_label = tfidf_data['prediction']
                    tfidf_prob = float(tfidf_data['probability']) * 100
                    tfidf_success = True
                except:
                    pass
            
            # Parse kết quả FastText
            fasttext_success = False
            if not isinstance(fasttext_response, Exception):
                try:
                    fasttext_data = fasttext_response.json()
                    fasttext_label = fasttext_data['prediction']
                    fasttext_prob = float(fasttext_data['probability']) * 100
                    fasttext_success = True
                except:
                    pass
            
            # Xóa message "Đang phân tích..."
            await status_msg.delete()
            
            # ========== TẠO EMBED RESPONSES ==========
            
            # Embed cho TF-IDF
            if tfidf_success:
                if tfidf_label == 'Scam':
                    tfidf_color = 0xFF0000  # Red
                    tfidf_icon = "🚨"
                    tfidf_status = "CẢNH BÁO"
                else:
                    tfidf_color = 0x00FF00  # Green
                    tfidf_icon = "✅"
                    tfidf_status = "AN TOÀN"
                
                tfidf_embed = discord.Embed(
                    title=f"🔷 TF-IDF Model",
                    description=f"{tfidf_icon} **{tfidf_status}**",
                    color=tfidf_color
                )
                tfidf_embed.add_field(name="Dự đoán", value=tfidf_label, inline=True)
                tfidf_embed.add_field(name="Độ tin cậy", value=f"{tfidf_prob:.2f}%", inline=True)
                tfidf_embed.add_field(name="Model", value="TF-IDF + Logistic Regression", inline=False)
            else:
                tfidf_embed = discord.Embed(
                    title="🔷 TF-IDF Model",
                    description="❌ **LỖI**: Không thể kết nối TF-IDF API",
                    color=0xFFA500  # Orange
                )
                tfidf_embed.add_field(name="Giải pháp", value="Kiểm tra `api_server.py` (port 5000)", inline=False)
            
            # Embed cho FastText
            if fasttext_success:
                if fasttext_label == 'Scam':
                    fasttext_color = 0xFF0000  # Red
                    fasttext_icon = "🚨"
                    fasttext_status = "CẢNH BÁO"
                else:
                    fasttext_color = 0x00FF00  # Green
                    fasttext_icon = "✅"
                    fasttext_status = "AN TOÀN"
                
                fasttext_embed = discord.Embed(
                    title=f"💜 FastText Model",
                    description=f"{fasttext_icon} **{fasttext_status}**",
                    color=fasttext_color
                )
                fasttext_embed.add_field(name="Dự đoán", value=fasttext_label, inline=True)
                fasttext_embed.add_field(name="Độ tin cậy", value=f"{fasttext_prob:.2f}%", inline=True)
                fasttext_embed.add_field(name="Model", value="FastText + Character N-grams", inline=False)
            else:
                fasttext_embed = discord.Embed(
                    title="💜 FastText Model",
                    description="❌ **LỖI**: Không thể kết nối FastText API",
                    color=0xFFA500  # Orange
                )
                fasttext_embed.add_field(name="Giải pháp", value="Kiểm tra `api_server_fasttext.py` (port 5001)", inline=False)
            
            # Gửi cả 2 embeds
            await message.channel.send(embeds=[tfidf_embed, fasttext_embed])
            
            # So sánh kết quả (nếu cả 2 đều thành công)
            if tfidf_success and fasttext_success:
                if tfidf_label == fasttext_label:
                    # Cả 2 đồng ý
                    comparison_embed = discord.Embed(
                        title="📊 Kết luận",
                        description=f"✅ **Cả 2 models đều đồng ý**: {tfidf_label}",
                        color=0x3B82F6  # Blue
                    )
                    comparison_embed.add_field(
                        name="Độ tin cậy trung bình", 
                        value=f"{(tfidf_prob + fasttext_prob) / 2:.2f}%",
                        inline=False
                    )
                else:
                    # 2 models khác nhau
                    comparison_embed = discord.Embed(
                        title="📊 Kết luận",
                        description=f"⚠️ **2 models cho kết quả khác nhau!**",
                        color=0xF59E0B  # Yellow/Warning
                    )
                    comparison_embed.add_field(name="TF-IDF", value=tfidf_label, inline=True)
                    comparison_embed.add_field(name="FastText", value=fasttext_label, inline=True)
                    comparison_embed.add_field(
                        name="💡 Lưu ý",
                        value="FastText xử lý typos/teencode tốt hơn. TF-IDF nhanh hơn.",
                        inline=False
                    )
                
                await message.channel.send(embed=comparison_embed)
        
        except Exception as e:
            await message.channel.send(f"❌ **Lỗi không mong đợi:** {str(e)}")

# Chạy bot
print("🚀 Đang khởi động Discord Bot (Dual Model)...")
print("📌 Cần chạy cả 2 servers:")
print("   - python api_server.py (port 5000)")
print("   - python api_server_fasttext.py (port 5001)")
client.run(DISCORD_TOKEN)
