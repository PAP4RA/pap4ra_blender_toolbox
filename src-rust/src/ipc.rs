use std::io::{self, BufRead, Write};

fn main() -> io::Result<()> {
    let stdin = io::stdin();
    let mut stdout = io::stdout();

    println!("run main.rs");

    // 標準入力から1行ずつ読み込み（Pythonからのメッセージを待機）
    for line in stdin.lock().lines() {
        let input = line?;

        // メッセージの解析・処理（仮応答）
        let response = format!("{{\"status\":\"ok\",\"received\":\"{}\"}}\n", input.trim());

        // 標準出力へ応答を送信
        stdout.write_all(response.as_bytes())?;
        stdout.flush()?; // パイプへ即座に押し出すために必須
    }

    Ok(())
}
