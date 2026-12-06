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

## 宿題

<!-- 基礎・実装・発展のどれか1つに取り組めば完了です。 -->

- 取り組んだレベル：基礎 / 実装 / 発展
- やったこと：
- 結果：
- 気づき・疑問：
