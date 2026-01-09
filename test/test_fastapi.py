# main.py
# FastAPI 기반 LUA 투자 앱 러프 구현
# 프로젝트 구조:
# - ckedu/
#   - app/
#     - __init__.py
#     - cmm.py  # 연결 및 공통 유틸 (MongoDB 연결, auth 등)
#     - 기능분류.py  # 기능 모듈 (e.g., 투자 채팅, 페르소나 선택 등)
#   - static/  # 이미지, CSS, JS (HTML5 지원)
#   - templates/  # Jinja 템플릿
#   - dic/  # Swagger API 문서 (자동 생성 사용)
# - .env  # 환경 변수 (MongoDB URI, Naver API 키 등)
# - manifest.json  # PWA manifest

import os
from fastapi import FastAPI, Request, Depends, HTTPException
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel
from motor.motor_asyncio import AsyncIOMotorClient
from dotenv import load_dotenv
import discord
from discord.ext import commands
import aiohttp
import asyncio

# .env 로드
load_dotenv()

# 환경 변수
MONGODB_URI = os.getenv("MONGODB_URI")
DISCORD_TOKEN = os.getenv("EMO_DISCORD_TOKEN")
NAVER_CLOVA_API_KEY = os.getenv("NAVER_CLOVA_API_KEY")
NAVER_OPEN_SEARCH_API_KEY = os.getenv("NAVER_OPEN_SEARCH_API_KEY")

# FastAPI 앱
app = FastAPI(title="LUA.ai", description="Lazy yoU Agent .. Level Up Asset 당신의 자산을 레벨업하세요", version="0.1")

# 정적 파일 마운트 (이미지, HTML5 등)
app.mount("/static", StaticFiles(directory="ckedu/app/static"), name="static")

# Jinja 템플릿
templates = Jinja2Templates(directory="app/templates")

# MongoDB 클라이언트 (app/cmm.py에 정의된다고 가정)
async def get_db():
    client = AsyncIOMotorClient(MONGODB_URI)
    db = client["lua_db"]
    try:
        yield db
    finally:
        client.close()

# 인증 상태 모델
class AuthStatus(BaseModel):
    user_id: str
    authenticated: bool

# 사용자 모델 (간단히)
class User(BaseModel):
    id: str
    name: str
    age: int
    persona: str  # e.g., "공격적인 MZ"

# Discord 봇 설정 (Discord 봇 채팅 통합)
intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix="!", intents=intents)

@bot.event
async def on_ready():
    print(f"Discord Bot logged in as {bot.user}")

@bot.command(name="invest_chat")
async def invest_chat(ctx, message: str):
    # Naver Clova 감정 분석 호출
    async with aiohttp.ClientSession() as session:
        async with session.post(
            "https://naveropenapi.apigw.ntruss.com/sentiment-analysis/v1/analyze",
            headers={"X-NCP-APIGW-API-KEY-ID": NAVER_CLOVA_API_KEY},
            json={"content": message}
        ) as resp:
            sentiment = await resp.json()
            # 감정 기반 응답 (러프)
            await ctx.send(f"감정 분석: {sentiment['document']['sentiment']} - 투자 조언: ...")

# Naver Open Search로 주식 차트/거래량 도식화 (API 호출 예시)
async def get_stock_chart(stock_code: str):
    async with aiohttp.ClientSession() as session:
        async with session.get(
            f"https://openapi.naver.com/v1/search/stock.json?query={stock_code}",
            headers={"X-Naver-Client-Id": NAVER_OPEN_SEARCH_API_KEY}
        ) as resp:
            data = await resp.json()
            # 차트 데이터 처리 (HTML5 Canvas로 도식화 위해 데이터 반환)
            return data  # 실제로는 차트 데이터 추출

# 메인 페이지: 5가지 페르소나 선택 화면 (이미지 기반)
@app.get("/", response_class=HTMLResponse)
async def main_page(request: Request):
    # 템플릿 렌더 (ckedu/templates/main.html에 5개 이미지 카드 구현)
    return templates.TemplateResponse("main.html", {"request": request, "personas": [
        {"name": "공격적인 MZ", "age": "남/26, 1등급 (공격투자형)", "img": "/static/user1.png"},
        {"name": "꼼꼼한 직장인", "age": "여/34, 2등급 (적극투자형)", "img": "/static/user2.png"},
        {"name": "안전지향적 부모", "age": "남/45, 3등급 (안정투자형)", "img": "/static/user3.png"},
        {"name": "모험적인 청년", "age": "여/22, 4등급 (모험투자형)", "img": "/static/user4.png"},
        {"name": "균형잡힌 중년", "age": "남/50, 5등급 (균형투자형)", "img": "/static/user5.png"}
    ]})

# 페르소나 이미지 선택 시: users, auth_status 읽고 투자 채팅으로 이동
@app.get("/select_persona/{persona_id}", response_class=RedirectResponse)
async def select_persona(persona_id: str, db=Depends(get_db)):
    # MongoDB에서 users, auth_status 읽기 (러프 예시)
    user = await db.users.find_one({"persona": persona_id})
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    auth_status = await db.auth.find_one({"user_id": user["_id"]})
    if not auth_status or not auth_status["authenticated"]:
        return RedirectResponse("/login")  # 인증 안 되면 로그인으로
    
    # 투자 채팅 창으로 리다이렉트 (Discord 봇 연동 or 내부 채팅)
    return RedirectResponse(f"/chat/{user['_id']}")

# 투자 채팅 페이지
@app.get("/chat/{user_id}", response_class=HTMLResponse)
async def chat_page(request: Request, user_id: str, db=Depends(get_db)):
    user = await db.users.find_one({"_id": user_id})
    # Naver Open Search로 주식 차트 데이터 가져오기 (예: 삼성전자)
    stock_data = await get_stock_chart("005930")
    return templates.TemplateResponse("chat.html", {
        "request": request,
        "user": user,
        "stock_chart": stock_data  # HTML5 Canvas에서 도식화 (JS로 구현)
    })

# API 엔드포인트 예시 (Swagger용, ckedu/dic에 문서)
@app.post("/api/invest_advice")
async def invest_advice(message: str):
    # Discord 봇으로 메시지 보내기 (러프)
    channel = bot.get_channel(1234567890)  # 채널 ID
    await channel.send(message)
    return {"advice": "투자 조언 생성 중..."}

# PWA 배포 설정 (manifest.json 제공)
@app.get("/manifest.json")
async def manifest():
    return {
        "short_name": "LUA",
        "name": "LUA.ai",
        "icons": [{"src": "/static/icon.png", "type": "image/png", "sizes": "192x192"}],
        "start_url": "/",
        "display": "standalone",
        "theme_color": "#000000",
        "background_color": "#ffffff"
    }

# HTTPS: Naver Cloud에서 배포 시 HTTPS 활성화 (FastAPI 자체로는 uvicorn --ssl-keyfile 등)
# GitHub: 코드 푸시
# 배포: Naver Cloud에 FastAPI 앱 배포 (Docker 등)

# Discord 봇 실행 (별도 루프)
async def run_bot():
    await bot.start(DISCORD_TOKEN)

# 앱 실행
if __name__ == "__main__":
    import uvicorn
    asyncio.create_task(run_bot())
    uvicorn.run(app, host="0.0.0.0", port=8000)

# 추가 구현 필요: templates/main.html, chat.html (Jinja로 이미지 클릭 이벤트, HTML5 Canvas로 차트)
# - main.html: 페르소나 카드 with <a href="/select_persona/{id}"><img src="{img}"></a>
# - chat.html: 채팅 UI, 주식 차트 <canvas id="stockChart"></canvas> with Chart.js (static에 포함)
# MongoDB 스키마: users, auth 컬렉션
# .env 예시:
# MONGODB_URI=mongodb://...
# DISCORD_TOKEN=...
# NAVER_CLOVA_API_KEY=...
# NAVER_OPEN_SEARCH_API_KEY=...