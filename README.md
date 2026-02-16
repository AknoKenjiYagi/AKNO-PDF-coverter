# NotebookLM PDF → Google Slides Converter

NotebookLMで作成したPDFスライドをGoogle Slidesへ変換するためのWebサービスです。
本リポジトリには、**要件定義・設計・実装・レビュー**までの成果物を含めています。

## 提供機能（MVP）
- PDFファイルのアップロード
- PDFページを画像化してGoogle Slidesへ1ページずつ貼り付け
- 変換ジョブのステータス取得
- ヘルスチェック

## ディレクトリ構成
- `docs/requirements.md`: 要件定義
- `docs/design.md`: アーキテクチャ設計/詳細設計
- `docs/review.md`: レビュー結果・改善提案
- `src/main.py`: FastAPIエントリポイント
- `src/services/`: 変換ロジック（PDF処理、Google Slides操作）
- `tests/`: APIのユニットテスト
- `Dockerfile`: Python 3.11 + FastAPI/Uvicorn実行イメージ
- `docker-compose.yml`: アプリ起動・テスト実行
- `requirements.txt`: 依存固定版

## ローカルセットアップ
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## ローカル実行
```bash
uvicorn src.main:app --reload
```

## Docker起動手順（推奨）

### 1) 通常環境（インターネット接続あり）
```bash
docker compose build
docker compose up -d app
curl -i http://localhost:8000/health
```
`HTTP/1.1 200 OK` が返れば正常です。

### 2) proxy制約環境
```bash
export HTTP_PROXY=http://your-proxy:port
export HTTPS_PROXY=http://your-proxy:port
export NO_PROXY=localhost,127.0.0.1

docker compose build
docker compose up -d app
curl -i http://localhost:8000/health
```

### 3) ネットワーク遮断環境（オフライン再現）
1. 接続可能な環境でwheelを収集
```bash
mkdir -p docker/wheels
pip download -r requirements.txt -d docker/wheels
```
2. オフライン環境で `PIP_NO_INDEX=1` を有効化
```bash
export PIP_NO_INDEX=1
docker compose build
docker compose up -d app
curl -i http://localhost:8000/health
```

## テスト（Docker）
```bash
docker compose run --rm test
```

## API
- `POST /v1/conversions`
  - `multipart/form-data`
  - `file`: PDFファイル
  - `title`: Google Slidesのタイトル
  - `folder_id` (optional): 保存先Google DriveフォルダID

- `GET /v1/conversions/{job_id}`
  - 変換ジョブの状態確認

## 環境変数
- `GOOGLE_APPLICATION_CREDENTIALS`: サービスアカウントJSONパス
- `GOOGLE_SLIDES_SHARE_WITH`: 作成したスライドを共有するメール（任意）

## 備考
- 本実装はMVPとしてインメモリのジョブ管理を採用しています。プロダクションではRedis + ワーカー化（Celery/RQ）を推奨。
- `pdf2image`を利用するため、実行環境に`poppler`が必要です（Dockerfileで導入済み）。
