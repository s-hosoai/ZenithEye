# ZenithEye

天釣りWebカメラを使った室内ロボット・デバイス位置認識システム。

## プロジェクト概要

- **目的**: 天井設置カメラ（天釣り）による真上視点（bird's eye view）での室内ロボット・デバイスのリアルタイム位置・方位・ID認識
- **入力**: Webカメラ映像（天井固定・俯瞰視点）
- **出力**: ロボット・デバイスの位置・方位・IDの認識結果

## 認識方式

物体認識（YOLO等）ではなく **LED光点認識** を採用。

各ロボット・デバイスに3点のLEDを三角形配置:

| LED | 数 | 動作 | 用途 |
|---|---|---|---|
| 前方 | 1点 | 時系列点滅パターン | ID識別 |
| 後方 | 2点 | 常時点灯 | 位置・方位算出 |

- 複数色のLEDを使用
- 複数個体の同時認識を想定

## 技術スタック

- **言語**: Python 3.13
- **環境管理**: uv
- **画像処理**: OpenCV 4.x
- **物体認識**: YOLOv8（後フェーズで組み合わせ予定）
- **カメラ**: Logitech C922n（天釣り設置）、1920x1080@30fps

## 開発フェーズ

1. **カメラ・OpenCV セットアップ** ← 完了
2. カメラキャリブレーション（スキップ）
3. **光点の抽出・座標変換** ← 完了
4. **屋内座標とカメラ座標のマッピング** ← 完了
5. 発光パターンからのID抽出

各フェーズ開始時に仕様をさらに詳細化する。

## ディレクトリ構成

```
ZenithEye/
├── CLAUDE.md            # このファイル
├── Chat.md              # チャットログ
├── pyproject.toml       # uv プロジェクト定義
├── .venv/               # 仮想環境（git管理外）
├── src/
│   ├── check_cameras.py    # カメラインデックス確認ユーティリティ
│   ├── capture.py          # カメラキャプチャ・LED検出オーバーレイ表示
│   ├── led_detector.py     # HSVマスキングによるLED光点検出（LEDDetector, LEDPoint）
│   ├── calibrate.py        # インタラクティブキャリブレーション（白色LED使用）
│   └── coordinate_mapper.py# ピクセル座標→屋内座標変換（CoordinateMapper）
├── models/              # 学習済みモデル
├── data/                # キャプチャ画像・テストデータ
└── docs/                # ドキュメント
```

## よく使うコマンド

```bash
# カメラインデックス確認
uv run src/check_cameras.py

# カメラ映像表示（q: 終了、s: フレーム保存、d: 検出ON/OFF）
uv run src/capture.py

# キャリブレーション（白色LEDを一点ずつ置いてSPACEで確定）
uv run src/calibrate.py
# 基準点ファイルを指定する場合
uv run src/calibrate.py data/calibration_points.json
```

## キャリブレーション手順

1. `data/calibration_points.json` に基準点の屋内座標(mm)を定義
2. `uv run src/calibrate.py` を実行
3. 画面の指示に従い、各基準点に白色LEDを置いて SPACE で確定
   - `R`: 直前のポイントをやり直し
   - `Q`: キャンセル
4. 完了後 `data/homography.npz` に保存、再投影誤差(RMSE mm)を表示

## 開発ルール

- コメントは WHY が非自明な箇所のみ記載（WHAT は不要）
- セキュリティ: ユーザー入力・外部APIの境界でのみバリデーション
- 不要な抽象化・将来の拡張を見越した設計は避ける

## チャットログ

各会話の要点を `Chat.md` に記録する。
Claude は会話の節目（仕様決定・実装完了・方針変更）ごとに `Chat.md` を更新すること。
