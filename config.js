/* バズたび 設定ファイル
   楽天ウェブサービス（https://webservice.rakuten.co.jp/）でアプリを登録すると発行される値を入れてください。
   空のままなら、宿の検索結果は「予約サイトへのボタン」表示になります。 */
window.FUTARIPP_CONFIG = {
  contactEmail: '',     // お問い合わせ用メールアドレス（運営者情報ページに表示。自宅住所などは載せません）
  a8: {
    jalan: '4BIZ59+7O968Q+14CS+BW8O2'   // A8.net じゃらんnet宿泊予約（提携済み）
  },
  rakuten: {
    applicationId: '',  // アプリID
    accessKey: '',      // アクセスキー
    affiliateId: '5b45d6a1.5b6879ab.5b45d6a2.bed6c188'     // 楽天アフィリエイトID（入れると宿へのリンクが報酬対象になります）
  }
};
