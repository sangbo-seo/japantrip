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
- 지금은 `06-site`의 HTML이 정본입니다. `03-content`의 md는 2026-10-22 이전 내용이므로 그대로 다시 생성하면 최신 수정이 사라집니다.
- 겨울 추천 페이지: `06-site/regions/winter/`
- 사진 갤러리: 원본 `05-assets/gallery`(용량 때문에 git 제외), 목록·설명·배치 `01-config/gallery.json`, 빌드 `scripts/gallery.py`. 모든 사진은 AI 생성 예시이며 페이지에 표시합니다.
- 수정 후 `python scripts/polish_site.py` 실행(갤러리, 사이트맵 포함), main에 push하면 Netlify가 배포합니다.
- 다시 확인할 것: 12월 18일 홋카이도 지진 주의 문구(12월 26일 이후 정리), 스카이라이너 2027년 3월 요금 인상 보도(공식 확인 전), 공항버스 막차 일부, 도시별 숙박세 일부.
