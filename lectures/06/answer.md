# 第6回 解答

## 演習

OpenAI（gpt-4.1-mini-2025-04-14）で再実行した結果。

- STEP 1 のツールの名前：直接登録は`search_materials`、`search_glossary`、`get_lecture_summary`、`make_quiz`、`save_learning_log`。用語集MCPは`glossary_search_glossary`（fetch・AWS追加後は計7個）。
- STEP 2 の [tool call]：

```text
[tool call]   glossary_search_glossary({"query":"3レベル"})
```

- STEP 3 の [tool call]：

```text
[tool call]   fetch_fetch({"url":"https://modelcontextprotocol.io/","max_length":600})
[tool call]   fetch_fetch({"url":"https://modelcontextprotocol.io/","start_index":600,"max_length":300})
```

- STEP 4 の [tool call]：

```text
[tool call]   aws_aws___search_documentation({"search_phrase":"Amazon S3 versioning","limit":1,"topics":["reference_documentation"]})
```

- 気づき・疑問：①と②は、講義資料にあるstdio方式、③はhttp方式。

### メモ（重要）

#### ツール・RAG・MCPの役割と流れ

- **ツール実行**：`app/agent.py`から、`app/tools.py`の関数（`search_glossary`、`get_lecture_summary`など）を呼ぶ。どれを呼ぶかは、エージェント内のLLMが質問・Instructions・Docstring・引数などを基に決める。
- **RAG**：`app/agent.py` → `app/tools.py`の`search_materials` → `app/retrieval.py`で検索語をベクトル化 → 検索DBから関連ページを取得 → LLMが取得した情報を根拠に回答する。
- **MCP**：ツールなどを共通のルールで接続する仕組み。今回の用語集検索は、`app/mcp_agent.py` → MCPサーバー（`app/mcp_server.py`）→ `app/tools.py`の`search_glossary` → `data/glossary.json`。エージェントを別ファイルに分けることは必須ではない。

現在の検索DBは`.cache/rag/openai.sqlite3`で、ページ単位の本文とベクトルを保持している。元の資料は`data/rag_data/lectures.json`で、現在の実装では検索結果の前後ページを追加するときにも読む。

#### ツールの種類（抜粋）

- `search_materials`：関連ページの本文・タイトル・ページ番号を返す。今回のRAGの入口。
- `search_glossary`：`data/glossary.json`から用語を検索する。
- `get_lecture_summary`：`data/lectures/各回.md`を読み、あらかじめ書かれた講義の要点を返す。

#### MCPの接続方法（今回の構成）

1. **自分で作ったサーバー**：`"command": "uv"`で用語集サーバーを手元で起動し、stdioで接続する。
2. **公開されているサーバー**：`"command": "uvx"`でfetchサーバーを取得・起動し、手元でstdio接続する。
3. **外部で動くサーバー**：`"url": "https://..."`を指定し、提供者のサーバー（例：AWS）にHTTPで接続する。

## 宿題

2026年12月12日、`lec06-retry`で復習した記録。

- 取り組んだレベル：実装（基礎のツール追加も実施）
- やったこと：`get_lecture_summary`と`make_quiz`をMCPで公開し、存在しない回を指定したときの`return`と`raise ValueError`の違いを確認した。
- 結果：`return`では「第99回の用語は用語集にありません。」がLLMに渡った。`raise ValueError`では、traceに`Error executing tool make_quiz`と表示された。
- 気づき・疑問：同じ文章を指定しても、戻り値として返す場合と例外にする場合では、モデルに伝わる内容が異なる。

### 比較した処理

`return`：文章を通常の戻り値として返す。

```python
return f"第{lecture}回の用語は用語集にありません。"
```

`raise ValueError`：同じ文章を例外のメッセージに指定し、エラーを発生させる。

```python
raise ValueError(f"第{lecture}回の用語は用語集にありません。")
```

このとき、traceには次のように表示された。

```text
[tool error]  glossary_make_quiz -> Error executing tool make_quiz
```

### メモ
#### MCPの中のどのツールを使うのか（用語集、演習概要、makeクイズ）は呼び出し元のLLMで決めている

**今回の構成では、呼び出し側（`app/mcp_agent.py`）のLLMが決めています。**

例えば「第2回のクイズを作って」なら、次の流れです。

1. **呼び出し側のLLM**  
   質問・Instructions・各ツールの説明を見て、`make_quiz`を選び、引数を`lecture=2`に決める。

2. **MCPクライアント → MCPサーバー**  
   選ばれたツール名と引数を送る。

3. **MCPサーバー**  
   指定された`tools.make_quiz(2)`を実行し、結果を返す。

4. **呼び出し側のLLM**  
   返された結果を使って、ユーザーへの回答を作る。

MCPサーバーは、公開したツールの名前・Docstring由来の説明・引数の情報をクライアントに提供します。**その情報を見て選択するのがLLMであり、今回のMCPサーバー内で選んでいるわけではありません。**

#### 発展のメモ（CodexのMCP実装を見る）

発展をCodexで行うなら、中心になるのは、**「自作の`app.mcp_agent.py`の代わりに、Codexから同じMCPサーバーを使うにはどう設定するか」**という比較です。教材上は調査課題なので、実際の接続まで行うことは必須ではありません。

Codex CLI・IDE拡張を対象にすると、調べる4項目は次のようになります。

1. **設定場所と形式**  
   演習は`app/mcp_servers.json`というJSONファイル。Codexは`config.toml`というTOML形式を使います。

2. **コマンドで起動する設定**  
   Codexでも`command`と`args`を指定します。さらに`cwd`で、サーバーを起動する作業フォルダを指定できます。

3. **URLで接続する設定**  
   Codexでも`url`を指定し、Streamable HTTPで接続できます。

4. **有効になる範囲**  
   `~/.codex/config.toml`はユーザー共通の設定、プロジェクト内の`.codex/config.toml`はそのプロジェクト向けの設定です。後者は、信頼済みのプロジェクトで読み込まれます。[公式MCPガイド](https://learn.chatgpt.com/docs/extend/mcp?surface=cli)

例えば、演習の設定をCodex向けに表すと、次の形です。`cwd`は実際のrepoの絶対パスに置き換えます。

```toml
[mcp_servers.glossary]
command = "uv"
args = ["run", "python", "-m", "app.mcp_server"]
cwd = "/実際の絶対パス/repo"

[mcp_servers.aws]
url = "https://knowledge-mcp.global.api.aws"
```

`cwd`は、今回の`uv run python -m app.mcp_server`を**どのプロジェクトで実行するか**を決めるために大切です。設定後は`codex mcp list`で登録内容を確認できます。[設定項目・確認コマンド](https://learn.chatgpt.com/docs/extend/mcp?surface=cli#configure-with-configtoml)

発展の記録には、この4項目の比較と、**調査日（今回なら2026年12月12日）・参照した公式URL**を書けば、課題の要点を押さえられます。

### 以前の提出記録（2026年12月7日）

PR用ブランチでは、既存の「利用可能な回を案内する処理」も保持している。

- 取り組んだレベル：実装
- やったこと：`make_quiz`をMCPで公開し、存在しない回には利用可能な回を`return`で案内するようにした。
- 結果：12月7日にOpenAIで第2回の出題と、第99回への案内を再確認。今回は候補の第1・2・3・4・6回が最終回答にも正しく伝わった。テスト82件成功。
- 気づき・疑問：以前の`raise ValueError`との比較では、モデルに詳しい案内が届かなかった。`return`でも言い換えが起こるため、ツール出力と最終回答を両方確認したい。

確認ログ：[通常の出題（12月7日）](results/quiz_valid_20261207.txt)／[範囲外のreturn（12月7日）](results/quiz_invalid_return_20261207.txt)／[以前の例外との比較](results/quiz_invalid_raise.txt)

やり直し用：`lec06-redo-start`に宿題実装前の状態（演習の記録あり）を保存。作業ツリーがクリーンな状態で`git switch -c lec06-practice-again lec06-redo-start`を実行すると、別ブランチで復習できる。
