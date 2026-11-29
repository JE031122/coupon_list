# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## 概要

YouTuber の動画概要欄からクーポンコードを自動抽出し、静的サイト（GitHub Pages）として公開するプロジェクト。ビルドツール・テスト・リンターは無い。依存は `requests` のみ（Python 3.12）。

- 公開ページ: https://je031122.github.io/coupon_list/
- 管理ページ: https://je031122.github.io/coupon_list/admin.html

## コマンド

```bash
pip install requests
YOUTUBE_API_KEY=... python update_coupons.py   # YouTube API → data.json（API クォータを消費）
python build_site.py                           # data.json + overrides.json → index.html（API キー不要）
```

HTML 生成ロジックだけを変えた場合は `build_site.py` だけを実行すれば確認できる（既存の `data.json` を再利用）。

## パイプライン

1. **`update_coupons.py`** — `CHANNELS` の各ハンドルについて、長尺（`UULF…`）とショート（`UUSH…`）のプレイリストから最新 `MAX_VIDEOS` 本ずつ取得し、`RECENT_DAYS` 日以内の動画だけを対象に概要欄を正規表現で解析する。
   - コード検出: `CODE_AFTER` / `CODE_QUOTED` / `CODE_COUPON`（キーワードを含む行）と、`STANDALONE`（前後の行にキーワードがある単独行）。
   - ブランドと購入先 URL は、**コードと同じ段落（空行で区切られたブロック）の中だけ**を近い順に探す（隣の段落の誤検出を防ぐため）。
   - ブランドが無い同じコードは、ブランド付きの同じコードがあれば捨てる。
   - 後処理として購入先の短縮 URL を展開し、展開後の URL からブランドが分からなかったものを補完する。
   - ブランド辞書は `brands.json`（`brands.py` の `load_brands()` で読み込み、`BRANDS` になる）。読めない・形式が違う場合はエラーで止まる。
   - `BRANDS` の名前と表記ゆれ（keys）はコード候補から除外される（`BRAND_WORDS`）。
2. **`build_site.py`** — `data.json` を読み込み、`brands.json` のブランド URL と表記ゆれで上書きし（読めなければ警告して `data.json` の値を使う）、`overrides.json` を適用して、単一ファイルの `index.html` を生成する（CSS/JS は `HTML_HEAD` / `HTML_TAIL` の文字列に直書き）。「チャンネル別」と「ブランド別」の 2 タブで、検索はひらがなとカタカナを区別せず、ブランドの表記ゆれでも当たる。

`index.html` と `data.json` は**生成物**だが、Pages で配信するためコミットしている。直接編集せず、生成スクリプト側を直すこと。

## 自動更新（`.github/workflows/update.yml`）

毎日 21:17 UTC（日本時間 6:17）に両スクリプトを実行し、`github-actions[bot]` が `index.html` と `data.json` を main に直接コミットして push する。そのため手元の main はすぐ古くなる。作業の前に `git pull` し、生成物のコンフリクトは再生成で解決すること。

## よく行う変更

- **チャンネル追加**: `update_coupons.py` の `CHANNELS` に `@handle` を追加する。
- **ブランド追加**: `brands.json` に `"表示名": {"keys": [...], "url": "..."}` を 1 行で追加する。keys は小文字に変換して部分一致で判定するので、短すぎる・一般的すぎる語は誤検出の元になる。JSON なので最後の要素の後ろにカンマを付けない・カンマ抜けに注意。URL と表記ゆれの変更は `python build_site.py` だけでページに反映できる（コード抽出への反映は次回の `update_coupons.py` 実行時）。
- **個別の誤抽出の補正**: `overrides.json`（`{code, channel, brand?, url?}` のリスト）を使う。照合は `code` とチャンネル名（`channel`）の完全一致。同じコードが複数あればブランド未確定（null）のものを優先して上書きする。

## 管理ページ（`admin.html`）

`data.json` を読んで、ブランド未確定のコードなどを一覧表示し、補正内容を外部の Cloudflare Worker（`coupon-overrides-api.jayendoh.workers.dev`、このリポジトリには無い）の `/overrides` に `X-Admin-Secret` ヘッダー付きで POST する。補正がサイトに反映されるのは次回の自動更新の後。辞書に未登録のブランドについては、`brands.json` の末尾（最後の `}` の直前）に貼り付ける行を生成する機能もある。先頭に貼ると判定の優先順位が変わる（`find_brand` は辞書の並び順で最初に当たったブランドを使う）ので、必ず末尾に足す。下書きの keys に入る仮の文字 `★` が残っていると `load_brands()` がエラーにする。`overrides.json` のスキーマや照合ルールを変えるときは、`admin.html` と Worker 側も合わせる必要がある。

## 作業ルール

- ユーザーへの返答は日本語で書く。
- コミットメッセージは日本語で書く。
- `index.html` と `data.json` は自動生成なので直接編集しない（見た目を変えるときは `build_site.py` を直す）。
- 作業を始める前に `git pull` で最新を取り込む。
- `git push` の前は必ずユーザーに確認を取る（`git commit` までは確認なしで進めてよい）。
- このPCでは `python` コマンドが使える。`brands.json` を編集したら、必ず `python -c "import brands; print(len(brands.load_brands()))"` で形式チェックを実行する。
- 変更が終わったら、やったこと・確認できなかったこと・注意点を報告する。
