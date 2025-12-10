# app.py
import os, json, random, uuid
from flask import Flask, send_from_directory, jsonify, request, session
from flask_cors import CORS
import openai
import csv
from datetime import datetime

openai.api_key = os.environ.get("OPENAI_API_KEY")
BASE_DIR = os.path.dirname(__file__)
RESULTS_PATH = os.path.join(BASE_DIR, "results.csv")

app = Flask(__name__, static_folder="static", static_url_path="/static")
CORS(app, supports_credentials=True)

# セッション用のSECRET_KEY（本番は環境変数等で）
app.secret_key = os.environ.get("SECRET_KEY", "dev-secret")

# index.html をトップで返す
@app.route("/")
def root():
    return send_from_directory("static", "index.html")

# 問題をJSONから読み込む
DATA_PATH = os.path.join(os.path.dirname(__file__), "questions.json")
with open(DATA_PATH, "r", encoding="utf-8") as f:
    # 構造: { "questions": [ { "id": "q1", "part": "Part5", "question": "...", "choices": ["A","B","C","D"], "correctIndex": 1, "explanation": "..." }, ... ] }
    DATA = json.load(f)
QUESTIONS = DATA.get("questions", [])
if not QUESTIONS:
    raise RuntimeError("questions.json に問題がありません。")

# セッションユーティリティ
def init_session():
    if "used_ids" not in session:
        session["used_ids"] = []        # 既に出題した元の question.id の履歴
    if "pending" not in session:
        session["pending"] = {}         # qkey -> correct_index（シャッフル後の位置）

# 再スタート
@app.route("/api/session/reset", methods=["POST"])
def reset_session():
    if "used_ids" not in session: session["used_ids"] = []
    if "pending" not in session:  session["pending"]  = {}
    session["used_ids"] = []
    session["pending"]  = {}
    session.modified = True
    return jsonify({"ok": True})

# ランダム出題（重複なしで選択肢シャッフル）
@app.route("/api/question/random", methods=["GET"])
# ランダム出題（重複なしで選択肢シャッフル）
@app.route("/api/question/random", methods=["GET"])
def get_random_question():
    init_session()
    used = set(session.get("used_ids", []))

    # クエリからパート指定を取得（例: "Part 5"）
    part = request.args.get("part")

    def make_pool(reset_used=False):
        """used をリセットするかどうかでプールを作るヘルパー"""
        nonlocal used
        if reset_used:
            session["used_ids"] = []
            used = set()

        if part:
            return [q for q in QUESTIONS 
                    if q["id"] not in used and q.get("part") == part]
        else:
            return [q for q in QUESTIONS if q["id"] not in used]

    # 未出題プール
    pool = make_pool(reset_used=False)
    if not pool:
        # 使い切ったらリセットして再シャッフル開始
        pool = make_pool(reset_used=True)
        if not pool:
            # それでも空なら全体コピー（安全策）
            pool = QUESTIONS.copy()

    # 1問抽選
    base = random.choice(pool)
    session["used_ids"].append(base["id"])

    # 選択肢シャッフル（正解位置を再計算）
    choices = list(base["choices"])
    indices = list(range(len(choices)))
    random.shuffle(indices)
    shuffled = [choices[i] for i in indices]
    correct_after = indices.index(base["correctIndex"])

    # 一時キー（クライアントに渡すID）
    qkey = str(uuid.uuid4())
    pending = session.get("pending", {})
    pending[qkey] = {
        "correctIndex": correct_after,
        "explanation": base.get("explanation", "")
    }
    session["pending"] = pending
    session.modified = True

    return jsonify({
        "id": qkey,
        "part": base.get("part"),
        "question": base["question"],
        "choices": shuffled
    })

# ---- 判定（サーバが保持している正解位置で照合）----
@app.route("/api/answer/check", methods=["POST"])
def check_answer():
    init_session()
    data = request.get_json() or {}
    qkey = data.get("id")
    ans_index = data.get("answerIndex")

    pending = session.get("pending", {})
    info = pending.get(qkey)
    if info is None:
        return jsonify({"error": "invalid or expired question id"}), 400

    correct_idx = info["correctIndex"]
    correct = (ans_index == correct_idx)

    # 使い終わった一時キーは掃除
    pending.pop(qkey, None)
    session["pending"] = pending
    session.modified = True

    return jsonify({
        "correct": correct,
        "correctIndex": correct_idx,                 # フロントのハイライト用
        "explanation": info.get("explanation", "")
    })

@app.route("/api/chat", methods=["POST"])
def chat_api():
    """AIと英会話するための簡単なチャット API"""
    data = request.get_json() or {}
    user_message = data.get("message", "").strip()

    if not user_message:
        return jsonify({"error": "message is required"}), 400

    try:
        # シンプルな Chat Completions の呼び出し例（モデルは適宜変更）
        response = openai.ChatCompletion.create(
            model="gpt-3.5-turbo",  # または gpt-4 など
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are a friendly English conversation partner for Japanese TOEIC learners. "
                        "Use simple and clear English. If the user's English has mistakes, gently correct them."
                    )
                },
                {"role": "user", "content": user_message}
            ]
        )
        reply = response.choices[0].message["content"]
        return jsonify({"reply": reply})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/api/result/log", methods=["POST"])
def log_result():
    """クイズ結果と実スコアをCSVに記録する"""
    data = request.get_json() or {}
    try:
        attempted = int(data.get("attempted", 0))
        correct   = int(data.get("correct", 0))
        predicted = int(data.get("predicted", 0))
        real      = int(data.get("real", 0))
        if real == 0:
            return jsonify({"ok": False, "skipped": True})
    except (TypeError, ValueError):
        return jsonify({"error": "invalid payload"}), 400

    gap = predicted - real  # プラスなら予測が高め

    # ヘッダー有りで追記
    file_exists = os.path.exists(RESULTS_PATH)
    with open(RESULTS_PATH, "a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        if not file_exists:
            writer.writerow(["timestamp", "attempted", "correct", "predicted", "real", "gap"])
        writer.writerow([
            datetime.now().isoformat(timespec="seconds"),
            attempted, correct, predicted, real, gap
        ])

    return jsonify({"ok": True})

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=True)
