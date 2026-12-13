# 第7回 解答

## 演習

<!-- アカウント ID・メールアドレス・トークン・パスワード・画面の URL は書かないでください。`aws sts get-caller-identity` の `Arn` にはメールアドレスが含まれるので貼りません。plan は、problem.md の STEP 3 の手順 5 のコマンド（`terraform show -no-color day7.tfplan | sed ...`）の結果から貼ります。終わらなかった STEP は、空欄のままでかまいません。 -->

- STEP 3 の plan の最後の行：
- STEP 3 の plan のうち、`aws_lambda_function.chat` のブロック（`# aws_lambda_function.chat will be created` の行から、対応する `}` まで）：

```text

```

- STEP 4 の apply の最後の行：
- STEP 4 の `cloudfront_distribution_id`：
- STEP 5 のログイン前の API の結果（`curl` の 1 行目）：
- STEP 5 の Lambda のログ（STEP 5 の手順 7 のコマンドで表示された行）：

```text

```

- 気づき・疑問：
  - 今回の `simplechat` は、これまでの `app.agent` とは別アプリ。RAG・ツール選択・MCPは使わず、質問と会話履歴をLLMへ送って回答する。
  - Bedrockは各種LLMをAPI経由で利用できるAWSサービス。今回はAmazon Nova Liteを使い、LambdaのPythonコードから呼び出す。
  - 画面はS3に保存し、CloudFrontから配信する。質問は「ブラウザ → API Gateway → Lambda → Bedrock」の順に届く。
  - AWSを操作するSSOログインと、アプリを使うCognitoのログインは別。未認証のAPI呼び出しで返る401は想定どおり。
  - Terraformのコード（IaC）が環境を定義し、stateが定義と実際のクラウドリソースの対応・状態を記録する。stateは既定ではローカル保存だが、今回は環境の破棄による紛失を防ぎ、必要な利用者で共有できるよう、権限管理されたS3に保存する。
  - `plan` で変更内容を確認し、`apply` でAWSへ反映する。Gitのcommit・pushだけではデプロイされない。CloudWatch Logsでモデル・トークン数・実行時間を確認し、費用の見積もりにも使う。
  - 公開URLは `simplechat/terraform` で `terraform output -raw cloudfront_url` により確認する。ログインID・パスワードは1Passwordに保存。Macを終了してもAWSのリソースは残るため、使い終わったら教材の手順で片付ける。

### 手元のメモ（原本）
- bedrock: awsが提供するllmを使えるサービス
- state: terraformで管理されたコード（IaC的な=デプロイ環境がコードで定義されたもの）と、クラウド上のリソースを紐づけるもの
  - そのままいくと実行環境のローカルにあり、消えてしまうので、これを適切な場所、みんなが見える＆消えないところに置く
- cloudfront_url = "https://d2hp28wf5t1npz.cloudfront.net"
  - ID、パスワードは1パスワードに保存

## 宿題

<!-- 基礎・実装・発展1・発展2の順に進め、できたところまで書いて提出します。 -->

- どこまで進んだか：実装（出力上限の変更・比較・復元まで確認）
- やったこと：`maxTokens`を512から128に変更して再デプロイし、回答とログを比較した後、512に戻した。
- 基礎の記録（動作・公開範囲・構成・月額試算。実装・発展1・発展2 は下の欄に書きます）：
- AI ツールを使った箇所と、自分で確かめた範囲：Codexに手順・planの読み方・記録整理を相談し、自分でコード変更、plan・apply、回答・ログの比較、復元を確認した。
- 気づき・疑問：出力上限に達すると文章の途中でも打ち切られる。元に戻す際も、ローカルの修正だけでなく再デプロイが必要。

### 実装 の記録

<!-- 実装まで進んだら書きます。 -->

- 変更したところと理由：`simplechat/lambda/index.py`の`maxTokens`を512→128に変更し、出力上限が回答に与える影響を確かめた。
- plan の差分：`aws_lambda_function.chat`の既存リソースを更新（`updated in-place`）。`~`は変更を表し、`source_code_hash`からコードの変更を把握できる。`last_modified`の`known after apply`は、更新日時が適用後に確定するという意味。

```text
# aws_lambda_function.chat will be updated in-place
Plan: 0 to add, 1 to change, 0 to destroy.
```

- planから変更対象・変更項目・件数の大枠を把握できた。今回は作成0件・更新1件・削除0件で、想定どおりLambdaだけの変更だった。
- 比較した質問：「AWS Lambdaとは何ですか。特徴を3つ挙げ、具体的な利用例と注意点も含めて詳しく説明してください。」
- 変更の前後の結果：入力はいずれも30トークン。出力は512→128トークンとなり、どちらも`stopReason: max_tokens`で終了した。変更後は特徴1つ目の説明途中で止まり、打ち切りが早くなった。
- 戻し方と、戻した結果：`maxTokens`を512に戻し、`terraform plan -out=day7.tfplan` → `terraform apply day7.tfplan`で再反映。自分で元の設定に戻ったことを確認した。

#### 学習メモ
- 以下で、変更の大凡を把握できる
Terraform will perform the following actions:

  # aws_lambda_function.chat will be updated in-place
  ~ resource "aws_lambda_function" "chat" {
        id                             = "simplechat-chat"
      ~ last_modified                  = "2026-12-12T19:28:29.736+0000" -> (known after apply)
      ~ source_code_hash               = "brxEawySDbKyPxuBaYHMWxOTTst568fAsfmeVyulcu0=" -> "6XQcLV384UsysWnRmNtZu7Sfh3ioUau0g0mqpPU1ccY=" # ←ここが変わったところ
        tags                           = {}
        # (30 unchanged attributes hidden)

        # (4 unchanged blocks hidden)
    }

Plan: 0 to add, 1 to change, 0 to destroy. # ←追加/変更/削除の数

### 発展1 の記録

<!-- 発展1 まで進んだら書きます。API キーは書きません。 -->

- 接続先と、使ったモデル：
- API の仕様（認証・リクエストとレスポンスの形）：
- API キーの渡し方：
- 観測した失敗と、その原因・修正の根拠：
- 動作の結果（Lambda のログなど）：
- 元に戻した結果（発展2 に進む場合。plan の最後の行と、ログの `Using model:`）：

### 発展2 の記録

<!-- 発展2 まで進んだら書きます。plan やログは、必要な部分を貼り付けてかまいません（アカウント ID・メールアドレスは伏せます。plan は STEP 3 の手順 5 のコマンドの結果から貼ります）。 -->

- 2-1 判断の基準（Green を出す前に決めたもの）：
- 2-1 Green の変更：
- 2-1 各段階の plan の最後の行（エイリアス化・カナリア・切り替え・切り戻し）：
- 2-1 カナリアの結果（バージョンごとの回数、ログで見た違い）：
- 2-1 切り替えたか、切り戻したか、その理由：
- 2-1 切り戻しにかかった時間：
- 2-1 Terraform を通さずに切り戻したときの plan と、どちらにそろえたか：
- 2-2 使った AI と、指示（貼り付け）：
- 2-2 ① デプロイの報告と、自分の判断：
- 2-2 ② カナリアの状況の報告と、自分の判断：
- 2-2 ③ 切り替えの報告と、自分の判断：
- 2-2 AI の誤り・ルールに反した動き、自分で行った 2-1 との違い：

## 片付け

<!-- 宿題まで書き終え、もう AWS を使わないと決めたときに片付けて、この欄を書いて push します。
     期限を過ぎても発展を続ける場合は「後で行う」を選んで予定の時期を書き、片付けたらこの欄を書き直して push します。 -->

- 片付けの状況：済 / 後で行う（予定の時期：　　）
- `terraform destroy` の最後の行：
- state 用のバケットの削除（`delete-state-bucket.sh` の最後の行。バケット名に含まれるアカウント ID は伏せます）：
