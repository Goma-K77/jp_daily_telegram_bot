
# JP Daily Telegram (N4×6 + N5×4 + 文 + カタカナ5)

매일 KST 09:00에 텔레그램으로 다음을 전송합니다.
- N4 단어 6 + N5 단어 4 (총 10)
- 문장 1 (히라가나/카타카나 + 한국어 뜻)
- 카타카나 5

## 사용법
1) 이 리포지토리 파일들을 그대로 깃허브 저장소에 업로드  
2) 저장소 **Settings → Secrets and variables → Actions**에 다음 등록  
   - `TELEGRAM_TOKEN` : BotFather 토큰  
   - `CHAT_ID` : 본인 chat_id  
3) **Actions** 탭에서 워크플로 수동 실행으로 테스트 또는 스케줄 자동 실행

## 날짜 오버라이드
- Actions → Run workflow 실행 시 `study_date`(YYYY-MM-DD)를 넣으면 그 날짜의 묶음을 전송합니다.

## 데이터 교체
- `n4_words.csv`, `n5_words.csv`, `sentences.csv`, `katakana_examples.csv`는 `date`로 묶여 있습니다.
- 같은 날짜의 레코드들이 6/4/1/5개씩 존재해야 정상 전송됩니다.
