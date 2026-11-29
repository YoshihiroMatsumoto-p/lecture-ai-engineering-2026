# 第6回の実装編をやり直す

宿題着手前の演習完了状態を `lec06-before-homework` ブランチに保存した。
保存地点は `b5c0af643ee82e865580c9aece5d5b23b575a643`。
OpenAIの設定と、用語集・fetch・AWSの接続設定は残っている。
第3回の `make_quiz` はすでにあるが、MCPへの公開と今回の範囲外メッセージの改善はまだない。

## やり直しを始める

`repo` 配下で実行する。`git status` に未コミットの変更があれば、先に保存・コミットする。

```bash
git status
git fetch origin
git switch -c lec06-retry origin/lec06-before-homework
```

これで宿題着手前の状態から、新しいブランチで取り組める。提出した実装と回答は `lec06` に残る。
`lec06-retry` がすでにある場合は、別の未使用名にするか、そのブランチに切り替える。

## 提出した実装に戻る

やり直し中の変更を先に保存・コミットしてから、次を実行する。

```bash
git switch lec06
```

`git reset --hard` や強制pushは不要。
