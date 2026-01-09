# auth.py
# 오픈뱅킹 테스트 - 1단계: 사용자 동의 URL 생성 및 code 받기
# python -m uvicorn ckedu.app.main:app --reload --host 0.0.0.0 --port 8000
# python .\ckedu\test\test_step3_auth.py
# http://localhost:8000/auth/callback

import os
import urllib.parse
import webbrowser
from dotenv import load_dotenv

load_dotenv()

# .env에서 필요한 값 불러오기
CLIENT_ID = os.getenv('OPENBANK_CLIENT_ID')
REDIRECT_URI = os.getenv('OPENBANK_CALLBACK_URL')
#REDIRECT_URI = "https://localhost:8000/openbank/callback"  # 로컬 테스트용 리다이렉트 URI
BASE_URL = os.getenv('OPENBANK_API_BASE_URL')

# 필수 값 확인
if not CLIENT_ID:
    print("❌ .env에 OPENBANK_CLIENT_ID를 설정해주세요!")
    exit(1)
if not REDIRECT_URI:
    print("❌ .env에 OPENBANK_CALLBACK_URL를 설정해주세요!")
    exit(1)

# Authorize URL 생성
def generate_authorize_url():
    params = {
        "response_type": "code",                    # OAuth 2.0 인증 요청 시 반환되는 형태
        "client_id": CLIENT_ID,                     # 애플리케이션(앱) 등록 시 발급받은 client_id
        "redirect_uri": REDIRECT_URI,               # 사용자인증이 성공하면 이용기관으로 연결되는 URL
        "scope": "login inquiry transfer",          # Access Token 권한 범위(다중 scope 가능)
        "client_info": "user1",                     # 테스트용 사용자 (user1~user5 또는 admin)
        "state": "b80BLsfigm9OokPTjy03elbJqRHOfGSY",# CSRF 방지용 임의 문자열 (원하는 값으로 변경 가능)
        "auth_type": "0",                           # 사용자인증타입 구분(0:최초인증, 2:인증생략)
        #"lang": "",                                 # 언어 설정 (한국어)
        "cellphone_cert_yn": "N",                    # 휴대폰 본인인증 여부 (Y/N)
        "authorized_cert_yn": "Y",                   # 공인인증서 사용여부 (Y/N)
        "account_hold_auth_yn": "N",                 # 계좌소유인증 사용여부 (Y/N)
        "register_info":"A"                          # 등록정보 종류(A:계좌, C:(신용/체크)카드) - 미지정 시 기본값 "A"
        #"accountinfo_yn":"",                        # 계좌통합조회 사용여부 (Y/N) (필요시 설정)
        #"accountinfo_api_tran_id":"",               # 계좌통합조회 API 거래고유번호 (필요시 설정)
        #"accountinfo_list_num":"",                  # 계좌통합조회 리스트번호 (필요시 설정)
        #"client_device_type":"",                    # 클라이언트 디바이스 타입 (필요시 설정)
        #"client_device_ip":"",                      # 클라이언트 디바이스 IP (필요시 설정)
        #"client_device_mac":"",                     # 클라이언트 디바이스 MAC 주소 (필요시 설정)
        #"client_device_id":"",                      # 클라이언트 디바이스 ID (필요시 설정)
        #"client_device_num":"",                     # 클라이언트 디바이스 번호 (필요시 설정)
        #"client_device_version":"",                 # 클라이언트 디바이스 버전 (필요시 설정)
        #"Kftc-Bfop-UserSeqNo":"",                   # 기존 고객의 사용자 일련번호 - 인증생략
        #"Kftc-Bfop-UserCI":"",                      # 사용자 CI(Connect Info) - 인증생략
        #"Kftc-Bfop-AccessToken":""                  # login scope을 포함한 토큰 - 인증생략
    }
    authorize_url = f"{BASE_URL}/oauth/2.0/authorize?{urllib.parse.urlencode(params)}"
    return authorize_url

if __name__ == "__main__":
    print("🔗 오픈뱅킹 테스트 - 1단계: 인가코드(code) 받기")
    print("=" * 70)

    url = generate_authorize_url()
    print(f"\n아래 URL을 브라우저에서 열어주세요:\n{url}\n")

    # 자동으로 브라우저 열기
    print("⏳ 자동으로 브라우저를 열고 있습니다... (안 열리면 위 URL을 직접 복사해서 열어주세요)\n")
    webbrowser.open(url)

    print("📝 다음 단계를 안내해드릴게요:")
    print("   1. 테스트 사용자 선택 (user1 ~ user5 또는 admin 중 하나)")
    print("   2. 조회/출금 동의 체크 후 [동의하기] 클릭")
    print("   3. 리다이렉트된 페이지의 주소창 URL에서")
    print("      'code=' 뒤에 나오는 긴 문자열을 복사하세요!")
    print("      예시: ...?code=AbCdEfGhIjKlMnOpQrStUvWxYz&state=...")
    print("\n   → 이 code 값을 2단계 스크립트에서 사용하면 access_token 발급 완료!")
    print("\n💡 2단계 스크립트는 별도로 준비되어 있어요. (step2_get_token.py)")
