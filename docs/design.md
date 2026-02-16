# 設計書

## 1. アーキテクチャ概要
- API層: FastAPI
- ドメイン層: ConversionService（ユースケース）
- インフラ層:
  - PDFRenderer（pdf2imageでページ画像化）
  - SlidesGateway（Google Slides/Drive API連携）

```
Client -> FastAPI -> ConversionService -> PDFRenderer
                                 \-> SlidesGateway -> Google APIs
```

## 2. API設計

### 2.1 POST /v1/conversions
- 入力: multipart/form-data
  - file: UploadFile(PDF)
  - title: str
  - folder_id: str | None
- 出力:
```json
{
  "job_id": "uuid",
  "status": "processing"
}
```

### 2.2 GET /v1/conversions/{job_id}
- 出力:
```json
{
  "job_id": "uuid",
  "status": "succeeded",
  "presentation_id": "...",
  "presentation_url": "https://docs.google.com/presentation/d/.../edit"
}
```

## 3. データモデル
- JobStatus: queued / processing / succeeded / failed
- ConversionJob:
  - job_id
  - status
  - title
  - error_message
  - presentation_id
  - presentation_url

## 4. 処理フロー
1. 受信ファイルの拡張子・MIME検証
2. 一時ディレクトリへ保存
3. PDFをページ画像へ変換
4. Google Slidesプレゼンテーション作成
5. 各ページ画像をDriveアップロード→Slidesに貼付
6. 完了時にURL返却

## 5. エラーハンドリング
- バリデーションエラー: 400
- 変換失敗: 500 + メッセージ
- 外部API失敗: 502相当で詳細ログ記録（レスポンスは簡潔）

## 6. セキュリティ
- サービスアカウント認証
- アップロードサイズ制限（将来: API Gatewayで制御）
- ファイル処理後の一時データ削除

## 7. 拡張計画
- 非同期ジョブキュー（Redis + Celery）
- フロントエンドUI（Next.js）
- OCR＋テキストレイヤ変換
