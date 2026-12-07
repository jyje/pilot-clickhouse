<div align="center">

# pilot-clickhouse

🚀 ClickHouse 데이터 추출과 분석을 Vue 대시보드로 살펴보는 파일럿입니다.

[English](README.md) / [한국어](README-ko.md) / [검증과 참고 자료](docs/overview.md)

</div>

Python API가 서비스 이벤트를 조회하고 분석한 결과를 Vue 화면에 보여줍니다. 기본 데모 모드는
데이터베이스 없이 합성 데이터를 사용하며, 화면에 출처가 표시됩니다. 실제 ClickHouse 모드에서는
설정한 인스턴스를 조회합니다.

## 빠른 시작

Python 3.15, uv, Node.js와 npm이 필요합니다.

```bash
cd src
uv sync
uv run uvicorn pilot_clickhouse.api:app --host 127.0.0.1 --port 8000
```

다른 터미널에서 다음을 실행하고 Vite가 출력하는 주소를 엽니다.

```bash
cd frontend
npm ci
npm run dev
```

로컬 ClickHouse 연결, 합성 데이터 적재, 검사 명령과 참고 자료는 [영문 안내](README.md)를
확인하세요. 실제 데이터베이스 연결 실패 시 데모 데이터로 자동 전환하지 않습니다.
