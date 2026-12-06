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
- 結果：12月7日にOpenAIで第2回の出題と、第99回への案内を再確認。今回は候補の第1・2・3・4・6回が最終回答にも正しく伝わった。テスト82件成功。
- 気づき・疑問：以前の`raise ValueError`との比較では、モデルに詳しい案内が届かなかった。`return`でも言い換えが起こるため、ツール出力と最終回答を両方確認したい。

確認ログ：[通常の出題（12月7日）](results/quiz_valid_20261207.txt)／[範囲外のreturn（12月7日）](results/quiz_invalid_return_20261207.txt)／[以前の例外との比較](results/quiz_invalid_raise.txt)

やり直し用：`lec06-redo-start`に宿題実装前の状態（演習の記録あり）を保存。作業ツリーがクリーンな状態で`git switch -c lec06-practice-again lec06-redo-start`を実行すると、別ブランチで復習できる。
