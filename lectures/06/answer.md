# 第6回 解答

## 演習

<!-- [tool call] の行は、表示された行をそのまま貼り付けてください。終わらなかった STEP は、空欄のままでかまいません。 -->

- STEP 1 のツールの名前：
- STEP 2 の [tool call]：
- STEP 3 の [tool call]：
- STEP 4 の [tool call]：
- 気づき・疑問：

## 宿題

<!-- 基礎・実装・発展のどれか1つに取り組めば完了です。 -->

- 取り組んだレベル：実装
- やったこと：`make_quiz`をMCPで公開し、存在しない回には利用可能な回を`return`で案内するようにした。
- 結果：OpenAIで第2回の出題と、第99回の`[tool return]`を確認。一時サーバーで`raise ValueError`と比較すると、`[tool error]`には`Error executing tool make_quiz`だけが届いた。
- 気づき・疑問：例外では詳しい案内が届かない場合がある。また、モデルが候補を「第1回〜第6回」と言い換え、未登録の第5回も含めたため、ツールの結果と最終回答の両方を確認したい。

確認ログ：[通常の出題](results/quiz_valid.txt)／[範囲外のreturn](results/quiz_invalid_return.txt)／[例外との比較](results/quiz_invalid_raise.txt)
