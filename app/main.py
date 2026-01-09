# app/main.py
# uvicorn ckedu.app.main:app --reload

import os
import json
from fastapi import FastAPI, Request, HTTPException, Body
from fastapi.responses import HTMLResponse, RedirectResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi import Query

from .cmm import get_db, get_stock_chart, get_clova_chatbot_response, get_clova_tts_audio

app = FastAPI(
    title="LUA.ai",
    description="Lazy yoU Agent .. Level Up Asset 당신의 자산을 레벨업하세요",
    version="0.1"
)

# 경로 설정
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
USERS_JSON_PATH = os.path.join(BASE_DIR, "data", "users.json")

# 정적 파일 및 템플릿
app.mount("/static", StaticFiles(directory=os.path.join(BASE_DIR, "static")), name="static")
templates = Jinja2Templates(directory=os.path.join(BASE_DIR, "templates"))

# 전역 변수
ALL_USERS = []
PERSONAS_DATA = []

@app.on_event("startup")
async def load_users_data():
    global ALL_USERS, PERSONAS_DATA
    try:
        with open(USERS_JSON_PATH, "r", encoding="utf-8") as f:
            ALL_USERS = json.load(f)
        PERSONAS_DATA = [u for u in ALL_USERS if "persona_name" in u]
        print(f"[LUA.ai] {len(PERSONAS_DATA)}명의 페르소나 데이터 로드 완료")
    except Exception as e:
        print(f"[LUA.ai Error] users.json 로드 실패: {e}")
        ALL_USERS = []
        PERSONAS_DATA = []

# 메인 페이지
@app.get("/", response_class=HTMLResponse)
async def main_page(request: Request):
    return templates.TemplateResponse("main.html", {
        "request": request,
        "personas": PERSONAS_DATA
    })

# 페르소나 선택
@app.get("/select_persona/{user_id}", response_class=RedirectResponse)
async def select_persona(user_id: str):
    if not any(u["user_id"] == user_id for u in PERSONAS_DATA):
        raise HTTPException(status_code=404, detail="Invalid persona")
    return RedirectResponse(f"/chat/{user_id}")

# 채팅 페이지
@app.get("/chat/{user_id}", response_class=HTMLResponse)
async def chat_page(request: Request, user_id: str):
    user = next((u for u in ALL_USERS if u["user_id"] == user_id), None)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    return templates.TemplateResponse("chat.html", {
        "request": request,
        "user": user
    })

# Clova 챗봇 응답 API 추가
@app.post("/api/chat")
async def chat_api(payload: dict = Body(...)):
    message = payload.get("message")
    persona = payload.get("persona", "공격적인 MZ")  # 기본값

    if not message:
        raise HTTPException(status_code=400, detail="Message is required")

    response_text = await get_clova_chatbot_response(message, persona)

    # 주식 차트 요청 확인 - 다양한 키워드 지원
    stock_data = None
    stock_keywords = [
        "주식차트", "stock chart", "주식시세", "시세", "차트", "보여줘", "표시해", "그려줘",
        "주가", "종가", "가격", "가격표시", "차트보여", "시세보여", "주식보여"
    ]
    if any(keyword in message for keyword in stock_keywords) or "stock" in message.lower():
        stock_data = await get_stock_chart("005930")

    return {"response": response_text, "stockData": stock_data}

# TTS 음성 스트리밍 엔드포인트 추가
@app.get("/api/tts")
async def tts_api(text: str):
    if not text:
        raise HTTPException(status_code=400, detail="Text parameter is required")
    
    audio_data = await get_clova_tts_audio(text)
    if not audio_data:
        raise HTTPException(status_code=500, detail="TTS generation failed")
    
    return StreamingResponse(io.BytesIO(audio_data), media_type="audio/mpeg")

# PWA manifest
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

# 오픈뱅킹 콜백 처리
@app.get("/auth/callback", response_class=HTMLResponse)
async def openbank_callback(
    code: str | None = Query(None),
    state: str | None = Query(None),
    error: str | None = Query(None)
):
    if code:
        return f"""
        <html>
            <head>
                <title>오픈뱅킹 인증 성공</title>
                <meta charset="UTF-8">
                <style>
                    body {{ font-family: 'Malgun Gothic', sans-serif; text-align: center; margin-top: 50px; background: #f0f2f5; }}
                    .container {{ max-width: 800px; margin: 0 auto; }}
                    .code-box {{ background: white; padding: 30px; border-radius: 12px; display: inline-block; margin: 20px; box-shadow: 0 4px 20px rgba(0,0,0,0.1); }}
                    .code {{ font-family: monospace; font-size: 18px; color: #1a73e8; word-break: break-all; background: #f1f3f5; padding: 10px; border-radius: 8px; }}
                    h1 {{ color: #1a73e8; }}
                    p {{ font-size: 16px; color: #555; }}
                </style>
            </head>
            <body>
                <div class="container">
                    <h1>🎉 오픈뱅킹 인가코드 성공적으로 받음!</h1>
                    <div class="code-box">
                        <p><strong>인가코드 (code):</strong></p>
                        <p class="code">{code}</p>
                    </div>
                    <div class="code-box">
                        <p><strong>상태 (state):</strong></p>
                        <p class="code">{state or "없음"}</p>
                    </div>
                    <p>이 code 값을 복사해서 토큰 발급 스크립트에 사용하세요!<br>
                    (실제 운영 시에는 백엔드에서 자동으로 토큰 교환해야 합니다.)</p>
                </div>
            </body>
        </html>
        """
    elif error:
        return f"""
        <html>
            <head>
                <title>오픈뱅킹 인증 실패</title>
                <meta charset="UTF-8">
                <style>
                    body {{ font-family: 'Malgun Gothic', sans-serif; text-align: center; margin-top: 50px; background: #ffebee; }}
                    h1 {{ color: #d32f2f; }}
                    .error {{ color: #d32f2f; font-size: 18px; }}
                </style>
            </head>
            <body>
                <h1>❌ 오픈뱅킹 인증 실패</h1>
                <p class="error">에러 코드: {error}</p>
                <p>브라우저 콘솔이나 URL을 확인해보세요.</p>
            </body>
        </html>
        """
    else:
        return """
        <html>
            <head>
                <title>오픈뱅킹 콜백 대기중</title>
                <meta charset="UTF-8">
                <style>
                    body {{ font-family: 'Malgun Gothic', sans-serif; text-align: center; margin-top: 50px; background: #fff3e0; }}
                    h1 {{ color: #f57c00; }}
                </style>
            </head>
            <body>
                <h1>⏳ 오픈뱅킹 콜백 도착</h1>
                <p>인가코드(code)를 기다리는 중입니다...</p>
                <p>인증 후 자동으로 리다이렉트됩니다.</p>
            </body>
        </html>
        """

# MongoDB에서 users, auth_status 읽고 투자 채팅으로 이동
if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
