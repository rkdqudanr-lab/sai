# 사이(SAI) Vercel 배포판

1. Supabase에서 **사이 전용 새 프로젝트**를 만든다. SQL Editor에서 `setup.sql` 전체를 실행한다. Data API가 활성화되어 있고 public 스키마가 노출되어 있는지 확인한다.
2. Supabase Project Settings / API Keys에서 Project URL과 `sb_secret_...` Secret key를 확인한다. 기존 service_role 키도 지원하지만 새 Secret key 권장. 키는 공유하거나 GitHub에 올리지 않는다.
3. 이 폴더의 내용 전체를 새 GitHub 저장소 루트에 올린다. `api`, `public`, `vercel.json`, `requirements.txt`가 루트에 있어야 한다.
4. Vercel Add New > Project에서 저장소 Import. Framework Preset은 Other, Root Directory는 이 파일들이 있는 경로. Output Directory는 public (vercel.json에서 지정). 환경 변수 `SUPABASE_URL`, `SUPABASE_SECRET_KEY` 두 개를 입력하고 Deploy. 환경 변수 수정 후에는 Redeploy.
5. 배포 주소에 접속해 닉네임을 입력하고 새 방 만들기. QR 또는 초대 링크를 다른 휴대폰에 보내 입장시키고 방장이 질문을 뽑는다.

- 별도 Python 서버 실행 없음. Vercel Python Function + Supabase Data API 사용.
- 질문 284개, 기존 디자인/사이콩/혼자 뽑기 유지. 초대 코드 6자리, 최대 50명, 방장 권한, 질문/답변자 공유, 다시 뽑기, 2초 셔플.
- 참가자는 별도 회원 가입 없이 랜덤 세션 토큰으로 인증. DB 직접 접근 권한은 공개하지 않는다.
- 동기화는 약 1.2초 간격 조회(셔플 중 약 0.3초)이며 WebSocket Realtime은 아니다. 탭이 백그라운드이면 브라우저가 조회를 지연할 수 있다. 사용량이 많으면 Realtime 전환 및 API 호출 제한 권장.
- 24시간 동안 활동이 없는 방은 입장 불가. 실제 레코드 삭제는 setup.sql 마지막 주석의 SQL을 주기 실행하거나 Supabase Cron으로 예약해야 한다.
- 공개 운영 전 Vercel Deployment Protection, 요청 제한/봇 방지, 비용 한도, 2대 이상 실기기 테스트를 권장한다. 현재는 소규모 모임용 MVP다.
