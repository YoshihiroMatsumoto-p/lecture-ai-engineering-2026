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

#### ツール、RAG、MCPのまとめ: 
  - ツール実行: app/agent.py → tools.py (search_glossary, get_lecture_summaryなど） を呼ぶ
    ※どれを呼ぶかは、エージェントがtoolsのDocstirngsに書いてある情報を元に決める
    例：用語集読み込み: app/agent.py → tools.py (search_glossary） → data/glossary.json
    例：講義要点： app/agent.py → tools.py (get_lecture_summary） → data/lectures/各回.md

  - RAG: app/agent.py → tools.py (search_materials) → app.retrievalが質問をベクトル化、その後ラグデータをベクトル検索
    → .cache/rag/openai.sqlite3がベクトル化されたDB。実態は、rag_data配下のラグデータ。チャンクに区切ったもの、lectures.jsonなど
    ※ツールを呼ぶのかは、エージェントが考えて決める

  - MCP: app/mcp_agent.py(本来的にはagent.pyでよいはずだが、今回はPGMを分けている)
    → MCPサーバー(app/mcp_server.py) → app/tools.py (search_glossary） → glossary.json

#### ※toolsの種類(抜粋):
  - search_materials: （ツール→RAG）関連ページの本文・タイトル・ページ番号を返す
  - search_glossary: （ツール、今回MCP化）用語集検索
  - get_lecture_summary: （ツール、今回MCP化）講義の要点を返す。

#### MCPの接続、呼び出しの方法: 
  1. 自分で作ったサーバー
    - つなぎ方: cmmand: uv
    - 環境: 自分のサーバー（今回だと用語集サーバー）
  2. 公開されているサーバー
    - つなぎ方: cmmand: uvx
    - 環境: 自分のサーバー（fetchサーバー）
  3. 外部で動くサーバー
    - つなぎ方: url: "https://..."
    - 環境: 提供者のサーバー（例：AWS）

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
