# LUA.ai - Level Up Asset

당신의 자산을 레벨업하는 AI 투자 상담 앱

## 프로젝트 개요

LUA.ai는 FastAPI 기반의 Progressive Web App(PWA)으로, HyperCLOVA X AI를 활용한 개인 맞춤형 투자 상담 서비스를 제공합니다. 사용자의 투자 성향에 따라 다양한 페르소나(공격적인 MZ, 꼼꼼한 직장인, 안전지향적 부모 등)를 선택하여 AI와의 대화를 통해 투자 조언을 받을 수 있습니다.

### 주요 기능

- **AI 투자 상담**: HyperCLOVA X 기반 챗봇을 통한 개인 맞춤형 투자 조언
- **주식 차트 조회**: Naver 검색 API를 활용한 실시간 주식 정보 제공
- **음성 합성**: Clova TTS를 통한 텍스트 음성 변환
- **오픈뱅킹 연동**: 금융 API를 통한 계좌 정보 조회 및 거래 지원
- **PWA 지원**: 모바일 앱처럼 설치 및 오프라인 사용 가능
- **다중 페르소나**: 투자 성향에 따른 다양한 AI 상담사 선택
- **실시간 채팅**: 웹소켓 기반 실시간 대화 인터페이스

## 프로젝트 구조

```
ckedu/
├── .env                    # 환경 변수 설정 파일
├── manifest.json           # PWA 매니페스트 파일
├── requirements.txt        # Python 의존성 패키지 목록
├── app/                    # FastAPI 애플리케이션
│   ├── __init__.py
│   ├── main.py            # FastAPI 메인 애플리케이션
│   └── cmm.py             # 공통 모듈 (DB 연결, API 호출 등)
├── data/                   # 데이터 파일
│   └── users.json         # 사용자 및 페르소나 데이터
├── static/                 # 정적 파일 (CSS, JS, 이미지 등)
│   ├── style.css          # 스타일시트
│   ├── chart.js           # 차트 라이브러리
│   ├── chart.umd.min.js   # 차트 라이브러리 (minified)
│   ├── icon*.png          # PWA 아이콘 파일들
│   └── user*.png          # 사용자 프로필 이미지
├── templates/              # Jinja2 템플릿
│   ├── main.html          # 메인 페이지 템플릿
│   └── chat.html          # 채팅 페이지 템플릿
└── test/                   # 테스트 파일들
    ├── __init__.py
    ├── cert.pem           # SSL 인증서
    ├── key.pem            # SSL 키
    └── test_*.py          # 다양한 테스트 스크립트
```

## 기술 스택

### 백엔드
- **FastAPI**: 고성능 웹 프레임워크
- **Uvicorn**: ASGI 서버
- **MongoDB**: NoSQL 데이터베이스 (Motor 드라이버 사용)
- **Jinja2**: 템플릿 엔진

### AI/ML
- **HyperCLOVA X**: 네이버 클로바 스튜디오 AI 모델
- **Clova TTS**: 네이버 음성 합성 API
- **OpenAI 호환 API**: 표준화된 API 인터페이스

### 외부 API
- **Naver 검색 API**: 주식 데이터 조회
- **오픈뱅킹 API**: 금융 거래 연동
- **Discord API**: Discord 봇 연동
- **Telegram API**: Telegram 봇 연동

### 프론트엔드
- **HTML5/CSS3**: 반응형 웹 디자인
- **JavaScript**: 동적 인터랙션
- **Chart.js**: 차트 시각화
- **PWA**: 프로그레시브 웹 앱

## 설치 및 실행 방법

### 1. 사전 요구사항

- Python 3.8 이상
- pip (Python 패키지 관리자)
- MongoDB Atlas 계정 (또는 로컬 MongoDB)
- 네이버 클라우드 플랫폼 계정 (Clova Studio, 검색 API)
- 오픈뱅킹 이용기관 등록

### 2. 프로젝트 클론 및 환경 설정

```bash
# 프로젝트 디렉토리로 이동
cd ckedu

# 가상환경 생성 및 활성화 (권장)
python -m venv venv
venv\Scripts\activate  # Windows
# source venv/bin/activate  # Linux/Mac

# 의존성 패키지 설치
pip install -r requirements.txt
```

### 3. 환경 변수 설정

`.env` 파일을 프로젝트 루트에 생성하고 다음 변수들을 설정하세요:

```env
# FastAPI 기본 설정
SECRET_KEY=your-secret-key-here
APP_ENV=development
HOST=0.0.0.0
PORT=8000
RELOAD=True

# MongoDB 연결
MONGODB_URI=mongodb+srv://username:password@cluster.mongodb.net/database

# Naver Clova Studio API
CLOVASTUDIO_API_KEY=your-clova-api-key

# Naver 검색 API
NAVER_OPEN_SEARCH_API_KEY=your-naver-client-id
NAVER_OPEN_SEARCH_API_SECRET=your-naver-client-secret

# Clova TTS API
NAVER_CLOVA_API_KEY=your-tts-api-key
NAVER_CLOVA_CLIENT_SECRET=your-tts-secret

# 오픈뱅킹 API
OPENBANK_CLIENT_ID=your-openbank-client-id
OPENBANK_CLIENT_SECRET=your-openbank-secret
OPENBANK_API_BASE_URL=https://developers.kftc.or.kr/proxy
OPENBANK_CALLBACK_URL=https://your-domain.com/auth/callback

# Discord 봇 (선택사항)
EMO_DISCORD_TOKEN=your-discord-token
CTG_DISCORD_TOKEN=your-discord-token

# Telegram 봇 (선택사항)
TELEGRAM_BOT_TOKEN=your-telegram-token
```

### 4. 데이터베이스 설정

MongoDB Atlas에서 데이터베이스를 생성하고 연결 문자열을 `.env`에 설정하세요.

### 5. 애플리케이션 실행

```bash
# 개발 모드 실행
uvicorn ckedu.app.main:app --reload --host 0.0.0.0 --port 8000

# 또는 Python 모듈로 실행
python -m ckedu.app.main
```

서버가 시작되면 http://localhost:8000 에서 애플리케이션에 접근할 수 있습니다.

### 6. PWA 설치 (선택사항)

브라우저에서 http://localhost:8000 에 접속한 후:

1. 브라우저의 주소창 오른쪽에 "앱 설치" 버튼이 나타납니다.
2. 버튼을 클릭하여 PWA를 설치합니다.
3. 설치된 앱은 오프라인에서도 사용할 수 있습니다.

## API 엔드포인트

### 메인 엔드포인트

- `GET /` - 메인 페이지 (페르소나 선택)
- `GET /chat/{user_id}` - 특정 페르소나와의 채팅 페이지
- `POST /api/chat` - AI 챗봇 응답 API
- `GET /api/tts` - 텍스트 음성 변환 API
- `GET /manifest.json` - PWA 매니페스트
- `GET /auth/callback` - 오픈뱅킹 콜백 처리

### 요청/응답 예시

#### 채팅 API
```bash
curl -X POST "http://localhost:8000/api/chat" \
     -H "Content-Type: application/json" \
     -d '{"message": "삼성전자 주식 어떻게 생각해?", "persona": "공격적인 MZ"}'
```

#### TTS API
```bash
curl "http://localhost:8000/api/tts?text=안녕하세요"
```

## 사용자 페르소나

현재 지원하는 투자 상담사 페르소나:

1. **공격적인 MZ** (user1)
   - 남/26, 공격투자형
   - 가상자산, 레버리지 투자 선호

2. **꼼꼼한 직장인** (user2)
   - 여/34, 적극투자형
   - ETF, 적립식 투자 전문

3. **안전지향적 부모** (user3)
   - 남/68, 안정형
   - 고정자산 보호, 원금 확보 우선

4. **사회초년생 입문자** (user4)
   - 여/24, 위험중립형
   - 교육 가이드, 소액 모의투자

5. **꿈나무 투자자** (user5)
   - 여/16, 안정추구형
   - 법정대리인 동의 필요, 교육 컨텐츠

## 테스트

프로젝트에는 다양한 테스트 스크립트가 포함되어 있습니다:

```bash
# FastAPI 테스트
python test/test_fastapi.py

# SSL 인증서 생성 테스트
python test/test_step1_create_pem.py

# 오픈뱅킹 콜백 테스트
python test/test_step2_callback.py

# 인증 테스트
python test/test_step3_auth.py

# 토큰 발급 테스트
python test/test_step4_token.py
```

## 배포

### 프로덕션 환경 설정

1. `.env` 파일에서 `RELOAD=False`, `APP_ENV=production`으로 변경
2. SSL 인증서 설정 (test/cert.pem, test/key.pem 사용 가능)
3. 리버스 프록시 (Nginx) 설정 권장
4. 환경에 맞는 포트 설정 (기본값: 80)

### Docker 배포 (선택사항)

```dockerfile
FROM python:3.9-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .
EXPOSE 8000

CMD ["uvicorn", "ckedu.app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

## 보안 고려사항

- API 키는 `.env` 파일에 저장하고 Git에 커밋하지 마세요
- 프로덕션에서는 강력한 `SECRET_KEY` 사용
- HTTPS 사용 권장
- 오픈뱅킹 API 사용 시 금융보안 준수

## 라이선스

이 프로젝트는 교육 및 연구 목적으로 개발되었습니다. 상업적 사용 시 별도 문의 바랍니다.

## 문의

프로젝트 관련 문의사항은 [이메일] 또는 [연락처]로 문의해주세요.