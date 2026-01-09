# 1. mkcert 설치 (Mac/Linux 예시)
#brew install mkcert
#brew install nss  # Firefox용 (선택)

# Windows라면: choco install mkcert

# 2. 로컬 CA 생성
#mkcert -install

# 3. localhost용 인증서 생성 (프로젝트 폴더에서 실행)
#mkcert localhost 127.0.0.1 ::1

# → localhost+2.pem과 localhost+2-key.pem 생성됨
# 이름을 cert.pem과 key.pem으로 변경
#mv localhost+2.pem cert.pem
#mv localhost+2-key.pem key.pem