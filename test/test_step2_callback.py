# main.py
# 오픈뱅킹 테스트 - HTTPS 로컬 서버 구현 (인가코드 받기용)
# uvicorn test_step2_callback:app --host 127.0.0.1 --port 8000 --ssl-keyfile key.pem --ssl-certfile cert.pem --reload

from fastapi import FastAPI
import uvicorn
import os

app = FastAPI()

@app.get("/")
def home():
    return {"message": "HTTPS로 접속 성공! 🎉"}

# 오픈뱅킹 callback 엔드포인트 예시
@app.get("/openbank/callback")
def openbank_callback(code: str = None, state: str = None, error: str = None):
    if code:
        return {
            "message": "인가코드 받음! 성공!",
            "code": code,
            "state": state,
            "tip": "이 code 값을 토큰 발급 스크립트에 붙여넣으세요!"
        }
    elif error:
        return {"error": error}
    else:
        return {"message": "callback 도착했지만 code 없음"}

if __name__ == "__main__":
    # HTTPS로 실행 (VSCode 터미널에서 python main.py 실행 시)
    uvicorn.run(
        "main:app",
        host="127.0.0.1",
        port=8000,
        ssl_keyfile="key.pem",      # 프라이빗 키 경로
        ssl_certfile="cert.pem",    # 인증서 경로
        reload=True                 # 개발 중 핫리로드 (선택)
    )