[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](https://opensource.org/licenses/MIT)
[![Version](https://img.shields.io/badge/version-0.1.0-green.svg)](https://github.com/watanabe3tipapa/site-uploader-pe)

# Site Uploader

GitHubリポジトリとホスティングサーバーを双方向で同期するためのツール（CLI / WebUI）。

主な用途はローカルのビルド成果物やサイトファイルをGitHubへコミット・pushすると同時に、SSH/SFTP経由でリモートサーバーへアップロードすることです。

## 主な機能

- GitHub同期: ローカルの変更をgit push
- サーバーアップロード: SSH/SFTPでリモートサーバーにファイルを送信
- CLI / WebUI 切替: ターミナルとブラウザの両方から操作可能

## 要求環境

- Python 3.8+
- SSH鍵認証が設定されたリモートサーバー（サーバー側に公開鍵を追加しておく必要があります）
- Git リポジトリ

プロジェクトのバージョンは pyproject.toml により 0.1.0 として定義されています。

## インストール

1. 依存パッケージをインストールする方法（リポジトリ内に requirements.txt が存在します）:

```bash
pip install -r requirements.txt
```

2. pyproject.toml にはコンソールスクリプトが定義されています（インストール時に有効になります）:

- site-uploader
- site-uploader-web

（これらは pyproject.toml の [project.scripts] セクションに定義されています）

※ 既存のREADMEでは「uv」を使う手順例が記載されています。環境によってはそのツールを用いて実行している例が掲載されています。

## 設定

設定ファイル: `config/config.yaml`

例（README内の実例をそのまま掲載）:

```yaml
server:
  # 接続先服务器的ホスト名またはIPアドレス
  host: "your-server.com"
  # SSHポート番号（デフォルト: 22）
  port: 22
  # サーバーログインユーザー名
  username: "your-username"
  # SSH秘密鍵のパス（~はホームディレクトリを指す）
  key_path: "~/.ssh/id_rsa"
  # サーバー上のアップロード先ディレクトリ
  remote_dir: "/var/www/html"

git:
  # Gitリモート名（通常はorigin）
  remote: "origin"
  # プッシュ先のブランチ
  branch: "main"

sync:
  # アップロード対象のローカルディレクトリ
  local_dir: "./public"
  # 除外パターン（.gitignoreと同じ記法）
  exclude_patterns:
    - "node_modules"
    - ".git"
    - "*.log"
```

設定項目の解説（README内の表を要約）:

- server.host: 接続先ドメインまたはIP
- server.port: SSHポート（通常22）
- server.username: サーバーログインユーザー
- server.key_path: SSH秘密鍵のパス（例: ~/.ssh/id_rsa）
- server.remote_dir: サーバー上のアップロード先ディレクトリ
- git.remote: Gitのリモート名（例: origin）
- git.branch: プッシュ先ブランチ（例: main）
- sync.local_dir: ローカルのアップロード対象ディレクトリ（例: ./public）
- sync.exclude_patterns: 除外するファイル/ディレクトリパターン

### SSH鍵の準備（例：macOS）

README に記載されている手順例:

1. 鍵ペアを生成（存在しない場合）:

```bash
ssh-keygen -t ed25519 -C "your-email@example.com"
```

2. 公開鍵をサーバーに追加:

```bash
ssh-copy-id -i ~/.ssh/id_ed25519.pub user@server.com
```

3. 接続確認:

```bash
ssh -i ~/.ssh/id_ed25519 user@server.com
```

## 使用方法（既存READMEの例）

CLI 実行の例（READMEにある実行例をそのまま紹介）:

```bash
# uv を使う例（既存READMEの手順）
uv run python -m src.cli
# または
uv run python src/cli.py
```

インストールしたコンソールスクリプトを使える場合は、pyproject.toml の定義により `site-uploader` が利用可能なはずです（環境によってインストールとパス設定が必要です）。

Web UI 実行の例（READMEにある実行例）:

```bash
uv run python -m src.webapp
# または
uv run python src/webapp.py
```

起動後、READMEの例ではブラウザで http://localhost:5000 を開くことが示されています。

※ 実際のコマンドやオプションの有無・振る舞いはリポジトリ内の実装（src 以下）で確認してください。READMEには以下のオプション例が記載されていますが、実装との整合性はコードでの確認を推奨します：

- -c, --config: 設定ファイルパス (デフォルト: config/config.yaml)
- -m, --message: Gitコミットメッセージ
- -v, --verbose: 詳細出力

## 動作フロー（README内記載）

1. GitHubへ push (git add → commit → push)
2. サーバーへ SFTP アップロード

## リポジトリ構成（主要ファイル）

このリポジトリには少なくとも次のファイル/ディレクトリが含まれます（現状のルート一覧に基づく）:

- .gitignore
- LICENSE
- README.md
- config/
- pyproject.toml
- requirements.txt
- src/

## 開発・保守状態

- バージョン: 0.1.0（pyproject.toml）
- 最終更新: 2026-03-30（リポジトリ情報）
- アーカイブ状態: アーカイブされていません（archived: false）

実装の詳細や最新の挙動は src 以下のコードと設定ファイルで確認してください。

## ライセンス

本プロジェクトは MIT ライセンスで公開されています（リポジトリ内の LICENSE と README のバッジに基づく）。

---

問題や詳細な使い方はリポジトリ内のコード (src/) と設定ファイル (config/config.yaml) を参照してください。
