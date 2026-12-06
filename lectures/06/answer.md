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

- 取り組んだレベル：実装
- やったこと：`make_quiz`をMCPで公開し、存在しない回には利用可能な回を`return`で案内するようにした。
- 結果：OpenAIで第2回の出題と、第99回の`[tool return]`を確認。一時サーバーで`raise ValueError`と比較すると、`[tool error]`には`Error executing tool make_quiz`だけが届いた。
- 気づき・疑問：例外では詳しい案内が届かない場合がある。また、モデルが候補を「第1回〜第6回」と言い換え、未登録の第5回も含めたため、ツールの結果と最終回答の両方を確認したい。

確認ログ：[通常の出題](results/quiz_valid.txt)／[範囲外のreturn](results/quiz_invalid_return.txt)／[例外との比較](results/quiz_invalid_raise.txt)
