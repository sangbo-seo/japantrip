# 일본여행정보 사이트 작업 폴더

한국인 가족·가성비 일본 여행 정보 사이트의 구조, 설정, 템플릿, 콘텐츠를 모아 둔 폴더입니다.

| 폴더 | 내용 |
|---|---|
| 00-docs | 설계 문서 (메뉴 구조는 대화 기록, 와이어프레임, 필드 정의) |
| 01-config | 메뉴, 지역, 필터, 카드 필드, 목록 페이지, 홈 블록 설정 (JSON) |
| 02-templates | 글 4종 + 도시 페이지 템플릿 |
| 03-content | 메뉴 6개에 대응하는 콘텐츠 폴더. 각 폴더의 _index.md 가 메뉴 페이지 |
| 04-tracking | 글 진행표(CSV), 게시 전 검증 게이트 |

## 규칙
- 폴더명은 영문 슬러그, 표시명은 각 _index.md 의 title 에 있습니다.
- 글 1건은 한 메뉴에만 둡니다.
- last_checked 가 비어 있으면 게시하지 않습니다.
- 가격·시간·제도 수치는 확인 전에는 비워 둡니다.

## 사이트 레이아웃 정리 스크립트
`06-site`의 HTML을 다시 만들었다면 아래 명령으로 공통 헤더·푸터, 메타 태그, 섹션 정리, webp 이미지를 다시 적용합니다. 여러 번 실행해도 결과가 같습니다.

```
pip install beautifulsoup4 pillow
python scripts/polish_site.py
```

## 코스 중심 정리
- `scripts/courses/*.html`: 일정 글 본문(하루 코스 타임라인). 고친 뒤 `python scripts/apply_courses.py` 실행
- `scripts/trim_prices.py`: 도시 가이드에서 숙박·식비·총예산 금액을 덜어 냄 (교통·입장 요금은 유지)
- 마지막에 항상 `python scripts/polish_site.py` 실행

## 2026-12-23 갱신
- `06-site`의 HTML과 `03-content`의 md가 같은 내용입니다(홈 제외).
  - HTML을 고쳤으면: `python scripts/content_sync.py export`
  - 원고를 고쳤으면: `python scripts/content_sync.py build`
  - 일치 확인: `python scripts/content_sync.py check` (different: 0)
- 일정 본문 조각 `scripts/courses/*.html`도 현재 본문과 같습니다. 일정 글을 다른 방법으로 고쳤다면 조각도 함께 갱신해야 `apply_courses.py`가 되돌리지 않습니다.
- 겨울 추천 페이지: `06-site/regions/winter/`
- 사진 갤러리: 원본 `05-assets/gallery`(git 제외), 설정 `01-config/gallery.json`, 빌드 `scripts/gallery.py`. 모든 사진은 AI 생성 예시이며 페이지에 표시합니다.
- 수정 후 `python scripts/polish_site.py` 실행, main에 push하면 Netlify가 배포합니다.
- 재확인 결과와 출처: `04-tracking/audit-2026-12-23.md`
- 다음에 볼 것: 12/26 이후 지진 주의 문구 정리, 2027-02-01 오키나와 숙박세 시행, 2027-03-13 스카이라이너 요금, 2027-04-01 도쿄·나가사키 숙박세 변경
