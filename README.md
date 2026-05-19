# 타이어 평치 적재 3D 시뮬레이터

기존 Python 코드의 계산 로직을 최대한 유지하면서, Streamlit 웹앱으로 볼 수 있도록 변환한 프로젝트입니다.

## 파일 구성

```text
.
├── app.py
├── requirements.txt
└── README.md
```

## 로컬 실행 방법

```bash
pip install -r requirements.txt
streamlit run app.py
```

## GitHub + Streamlit Cloud 배포 방법

1. GitHub에서 새 Repository를 만듭니다.
2. 이 폴더 안의 `app.py`, `requirements.txt`, `README.md`를 업로드합니다.
3. Streamlit Community Cloud에 접속합니다.
4. `New app`을 선택합니다.
5. GitHub Repository를 연결합니다.
6. Main file path에 `app.py`를 입력합니다.
7. Deploy를 누르면 사이트로 볼 수 있습니다.

## 기본 컨테이너 치수

- Width: 2352 mm
- Length: 12032 mm
- Height: 2698 mm

앱 사이드바에서 컨테이너 내부 치수와 타이어 규격을 수정할 수 있습니다.

## 주의사항

본 모델은 단순 기하학 기반 적재 수량 산정 모델입니다. 실제 적재 가능성은 작업 방식, 타이어 변형, 마찰, 안전 기준 등에 따라 달라질 수 있습니다.
