# 第7回 解答

## 演習

AWSアカウントをまだ利用できないため、plan・apply・公開URLでの動作確認は未実施。

## 宿題

- どこまで進んだか：実装のコード変更とローカル検証まで。基礎・実装のAWSでの確認は未完了。
- やったこと：Lambdaの`maxTokens`を512から128へ変更し、出力上限による違いを比較する準備をした。
- 基礎の記録：構成は教材のCloudFront・S3・Cognito・API Gateway・Lambda・Bedrock。コード上は画面を公開し、APIはCognito認証、利用者は許可したメールアドレスに限定する。実際の認証・ログ・月額試算は未確認。
- AIツールを使った箇所と、自分で確かめた範囲：Codexに変更とローカル検証を依頼。本人によるAWSでの確認は後日実施する。
- 気づき・疑問：出力上限を小さくすると回答が途中で切れる可能性がある。コードの変更だけでなく、planと実際の回答・トークン数も確認したい。

### 実装の記録

- 変更したところと理由：`simplechat/lambda/index.py`の`maxTokens`のみ512→128。回答の長さと打ち切りの違いを比較するため。
- planの差分：未実施。想定は`aws_lambda_function.chat`の`source_code_hash`更新だが、実際のplanで確認する。
- 変更前後の結果：Bedrock通信をスタブに置き換え、同じ質問で送信上限が512→128になること、質問・会話履歴が保たれることを確認。実際のLLM回答の比較ではない。[ローカル確認結果](results/local_check.json)
- 戻し方と結果：`git restore --source=lec07-before-homework -- simplechat/lambda/index.py`で戻せる。復元元コードが512を送ることはメモリ上で確認済み。AWSでの切り戻しは未実施。

### AWSが使えるようになったら

1. 作業ツリーがクリーンな状態で`git switch -c lec07-practice-again lec07-before-homework`を実行し、実装前から復習する。
2. [problem.md](problem.md)のSTEP 1〜5で初回デプロイし、512の状態で質問・回答・ログを保存する。
3. `maxTokens`を128に変更し、planの差分を読んでapply。同じ質問で比較し、512へ戻す際もplan・applyと動作確認を行う。

## 片付け

AWSリソースは今回作成していない。後日デプロイしたら、確認・記録後に教材の片付け手順を実施する。
