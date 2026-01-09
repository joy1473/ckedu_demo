# app/cmm.py
import os
import io
import json
import aiohttp
from motor.motor_asyncio import AsyncIOMotorClient
from urllib.parse import urlparse
from dotenv import load_dotenv
from openai import AsyncOpenAI  # ← 추가: pip install openai

# .env 파일 경로를 프로젝트 루트로 설정 (cmm.py가 app/ 폴더에 있으므로 상위 디렉토리)
env_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), '.env')
load_dotenv(env_path)
print("로드된 CLOVASTUDIO_API_KEY:", os.getenv("CLOVASTUDIO_API_KEY"))  # 터미널에 키가 찍혀야 함!

# 환경 변수
MONGODB_URI = os.getenv("MONGODB_URI")
NAVER_OPEN_SEARCH_API_KEY = os.getenv("NAVER_OPEN_SEARCH_API_KEY")
NAVER_OPEN_SEARCH_API_SECRET = os.getenv("NAVER_OPEN_SEARCH_API_SECRET")
NAVER_CLOVA_API_KEY = os.getenv("NAVER_CLOVA_API_KEY")  # TTS용
CLOVASTUDIO_API_KEY = os.getenv("CLOVASTUDIO_API_KEY")

if not CLOVASTUDIO_API_KEY:
    raise ValueError("CLOVASTUDIO_API_KEY 환경 변수가 설정되지 않았습니다! .env 파일 확인하세요.")

# OpenAI 호환 클라이언트 (한 번만 생성해두고 재사용 추천)
clova_client = AsyncOpenAI(
    api_key=CLOVASTUDIO_API_KEY,
    base_url="https://clovastudio.stream.ntruss.com/v1/openai"  # OpenAI 호환 베이스 URL
)

# MongoDB 연결 제너레이터 (변경 없음)
async def get_db():
    client = AsyncIOMotorClient(MONGODB_URI)
    parsed_uri = urlparse(MONGODB_URI)
    db_name = parsed_uri.path.strip("/")
    if not db_name:
        raise ValueError("MONGODB_URI에 데이터베이스 이름이 포함되어 있지 않습니다!")
    db = client[db_name]
    try:
        yield db
    finally:
        client.close()

# Naver Open Search 주식 데이터 가져오기 (변경 없음)
async def get_stock_chart(stock_code: str = "005930"):
    if not NAVER_OPEN_SEARCH_API_KEY:
        print("[Warning] NAVER_OPEN_SEARCH_API_KEY가 없습니다. fallback 데이터 사용")
        return {"items": []}

    url = f"https://openapi.naver.com/v1/search/stock.json?query={stock_code}"
    headers = {
        "X-Naver-Client-Id": NAVER_OPEN_SEARCH_API_KEY,
        "X-Naver-Client-Secret": NAVER_OPEN_SEARCH_API_SECRET
    }
    async with aiohttp.ClientSession() as session:
        async with session.get(url, headers=headers) as resp:
            if resp.status == 200:
                return await resp.json()
            else:
                print(f"[Naver API Error] {resp.status}")
                return {"items": []}

# HyperCLOVA X 챗봇 응답 (OpenAI 호환 방식으로 완전 변경)
async def get_clova_chatbot_response(user_message: str, persona: str = "공격적인 MZ", model: str = "HCX-005") -> str:
    if not CLOVASTUDIO_API_KEY:
        return "챗봇 설정이 안 되어 있어요. 관리자에게 문의하세요."

    system_prompt = f"""
    당신은 {persona} 타입의 투자 전문가입니다.
    사용자의 투자 고민이나 질문에 친근하고 전문적으로 답변해주세요.
    답변은 간결하고 실질적이며, 위험 경고도 적절히 포함하세요.
    한국어로만 답변하세요.
    """

    try:
        response = await clova_client.chat.completions.create(
            model=model,  # "HCX-007" 또는 "HCX-005" 등 자유롭게 변경 가능
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_message}
            ],
            max_tokens=512,
            temperature=0.7,
            top_p=0.8
            # HCX-007 사용 시 추론 강도 조절 가능
            # extra_body={"thinking": {"effort": "high"}}  # low/medium/high
        )
        return response.choices[0].message.content
    except Exception as e:
        print(f"[Clova Chatbot Error] {e}")
        return "죄송해요, 현재 챗봇 연결에 문제가 있어요. 잠시 후 다시 시도해주세요. (임시 응답: 투자에는 항상 위험이 따릅니다. 신중하게 결정하세요!)"

# Clova TTS 음성 생성 (변경 없음, 기존이 잘 동작함)
async def get_clova_tts_audio(text: str) -> bytes:
    if not text:
        return b""

    tts_url = "https://naveropenapi.apigw.ntruss.com/tts-premium/v1/tts"

    payload = {
        "speaker": "nara",
        "volume": "0",
        "speed": "0",
        "pitch": "0",
        "format": "mp3",
        "text": text
    }

    headers = {
        "X-NCP-APIGW-API-KEY-ID": NAVER_CLOVA_API_KEY,
        "X-NCP-APIGW-API-KEY": os.getenv("NAVER_CLOVA_API_SECRET", NAVER_CLOVA_API_KEY),
        "Content-Type": "application/json"
    }

    async with aiohttp.ClientSession() as session:
        async with session.post(tts_url, headers=headers, json=payload) as resp:
            if resp.status == 200:
                return await resp.read()
            else:
                error_text = await resp.text()
                print(f"[TTS API Error] {resp.status} - {error_text}")
                return b""