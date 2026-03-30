[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](https://opensource.org/licenses/MIT)
[![Version](https://img.shields.io/badge/version-0.1.0-green.svg)](https://github.com/watanabe3tipapa/site-uploader-pe)


# Site Uploader

GitHubとホスティングサーバーに双向同期するCLI/WebUIツール

## 機能

- **GitHub同期**: ローカルの変更をgit push
- **サーバーアップロード**: SSH/SFTPでリモートサーバーにファイルを送信
- **CLI/WebUI切替**: ターミナルからもブラウザからも実行可能

## インストール

### uvを使用する場合（推奨）

```bash
uv sync
```

### pipを使用する場合

```bash
pip install -r requirements.txt
```

## 設定

`config/config.yaml` を編集:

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

### 設定項目解説

#### server セクション
| 項目 | 説明 | 例 |
|------|------|-----|
| host | 接続先服务器的ドメインまたはIP | `example.com` または `192.168.1.100` |
| port | SSHポート番号 | `22`（デフォルト） |
| username | サーバーログインユーザー | `ubuntu`、`admin` |
| key_path | SSH秘密鍵のパス | `~/.ssh/id_rsa`、`~/.ssh/id_ed25519` |
| remote_dir | アップロード先ディレクトリ | `/var/www/html`、`~/public_html` |

#### git セクション
| 項目 | 説明 | 例 |
|------|------|-----|
| remote | Gitリモート名 | `origin` |
| branch | プッシュ先ブランチ | `main`、`master`、`develop` |

#### sync セクション
| 項目 | 説明 | 例 |
|------|------|-----|
| local_dir | アップロード対象ディレクトリ | `./public`、`./dist`、`./build` |
| exclude_patterns | 除外ファイル/ディレクトリ | `node_modules`、`.git`、`*.log` |

### SSH鍵の準備（Mac）

1. 鍵ペアがない場合、生成:
   ```bash
   ssh-keygen -t ed25519 -C "your-email@example.com"
   ```

2. 公開鍵をサーバーに追加:
   ```bash
   ssh-copy-id -i ~/.ssh/id_ed25519.pub user@server.com
   ```

3. 動作確認:
   ```bash
   ssh -i ~/.ssh/id_ed25519 user@server.com
   ```

### 設定例

**例1: VPS（ConoHa、Xserverなど）**
```yaml
server:
  host: "133.125.99.99"
  port: 22
  username: "root"
  key_path: "~/.ssh/id_ed25519"
  remote_dir: "/var/www/html"

git:
  remote: "origin"
  branch: "main"

sync:
  local_dir: "./public"
  exclude_patterns:
    - "node_modules"
    - ".git"
    - ".DS_Store"
    - "*.log"
```

**例2: 共有サーバー**
```yaml
server:
  host: "example.com"
  port: 22
  username: "youruser"
  key_path: "~/.ssh/id_rsa"
  remote_dir: "/home/youruser/public_html"

git:
  remote: "origin"
  branch: "main"

sync:
  local_dir: "./dist"
  exclude_patterns:
    - "node_modules"
    - ".git"
```

## 使用方法

### CLI版

```bash
uv run python -m src.cli
# または
uv run python src/cli.py
```

オプション:
- `-c, --config`: 設定ファイルパス (デフォルト: config/config.yaml)
- `-m, --message`: Gitコミットメッセージ
- `-v, --verbose`: 詳細出力

### WEBUI版

```bash
uv run python -m src.webapp
# または
uv run python src/webapp.py
```

ブラウザで http://localhost:5000 を開く

## 動作フロー

1. GitHubへpush (git add → commit → push)
2. サーバーにSFTPアップロード

## 必要環境

- Python 3.8+
- SSH鍵認証が設定されたリモートサーバー
- GitHubリポジトリ

## ライセンス

MIT
