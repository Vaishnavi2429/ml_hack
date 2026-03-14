from flask import Flask, render_template, request, redirect, url_for, session, jsonify, flash
from werkzeug.security import generate_password_hash, check_password_hash
from pymongo import MongoClient
from bson import ObjectId
import joblib
import os
import io
import contextlib
import sys
import random

app = Flask(__name__)
app.secret_key = "super_secret_key_change_me"

MONGO_URI = "mongodb+srv://abhinayabandaru8_db_user:abhi2005@cluster0.i3w4t4f.mongodb.net/selfassess?retryWrites=true&w=majority&appName=Cluster0"
client = MongoClient(MONGO_URI)
db = client["selfassess"]

users_col = db["users"]
submissions_col = db["submissions"]
competitions_col = db["competitions"]
competition_submissions_col = db["competition_submissions"]
competition_discussions_col = db["competition_discussions"]
aptitude_scores_col = db["aptitude_scores"]
aptitude_quizzes_col = db["aptitude_quizzes"]
communication_scores_col = db["communication_scores"]
communication_practice_col = db["communication_practice"]
interview_scores_col = db["interview_scores"]
user_scores_col = db["user_scores"]
mock_interview_results_col = db["mock_interview_results"]

model_path = "model.pkl"
model_bundle = None
model = None
if os.path.exists(model_path):
    try:
        model_bundle = joblib.load(model_path)
        model = model_bundle["model"]
        feature_names = model_bundle.get("feature_names", [])
    except Exception as e:
        print("Warning: could not load model.pkl:", e)


# Hidden judge testcases (kept on server, not sent to browser)
CODING_PROBLEMS = [
    {
        "problem_id": "array_easy_1",
        "title": "Find Maximum in Array",
        "description": "Given an array of integers, return the maximum element.",
        "difficulty": "Easy",
        "topic": "Arrays",
        "starter_code": (
            "class Solution(object):\n"
            "    def findMax(self, arr):\n"
            "        \"\"\"\n"
            "        :type arr: List[int]\n"
            "        :rtype: int\n"
            "        \"\"\"\n"
            "        # TODO: return the maximum value\n"
            "        pass\n"
            "\n"
            "def main():\n"
            "    n = int(input().strip())\n"
            "    arr = list(map(int, input().split()))\n"
            "    sol = Solution()\n"
            "    print(sol.findMax(arr))\n"
            "\n"
            "if __name__ == '__main__':\n"
            "    main()\n"
        ),
        "samples": [{"input": "5\n1 5 3 2 4\n", "output": "5\n"}],
    },
    {
        "problem_id": "array_medium_1",
        "title": "Second Largest Element",
        "description": "Return the second largest DISTINCT element in the array. If all elements are equal, return that element.",
        "difficulty": "Medium",
        "topic": "Arrays",
        "starter_code": (
            "class Solution(object):\n"
            "    def secondLargest(self, arr):\n"
            "        \"\"\"\n"
            "        :type arr: List[int]\n"
            "        :rtype: int\n"
            "        \"\"\"\n"
            "        # TODO: return the second largest DISTINCT value\n"
            "        pass\n"
            "\n"
            "def main():\n"
            "    n = int(input().strip())\n"
            "    arr = list(map(int, input().split()))\n"
            "    sol = Solution()\n"
            "    print(sol.secondLargest(arr))\n"
            "\n"
            "if __name__ == '__main__':\n"
            "    main()\n"
        ),
        "samples": [{"input": "4\n10 5 8 20\n", "output": "10\n"}],
    },
    {
        "problem_id": "string_easy_1",
        "title": "Reverse String",
        "description": "Given a string, return the reversed string.",
        "difficulty": "Easy",
        "topic": "Strings",
        "starter_code": (
            "class Solution(object):\n"
            "    def reverseString(self, s):\n"
            "        \"\"\"\n"
            "        :type s: str\n"
            "        :rtype: str\n"
            "        \"\"\"\n"
            "        # TODO: return reversed string\n"
            "        pass\n"
            "\n"
            "def main():\n"
            "    s = input().rstrip('\\n')\n"
            "    sol = Solution()\n"
            "    print(sol.reverseString(s))\n"
            "\n"
            "if __name__ == '__main__':\n"
            "    main()\n"
        ),
        "samples": [{"input": "hello\n", "output": "olleh\n"}],
    },
    {
        "problem_id": "string_medium_1",
        "title": "Check Palindrome String",
        "description": "Return 'YES' if the string is a palindrome, else return 'NO'.",
        "difficulty": "Medium",
        "topic": "Strings",
        "starter_code": (
            "class Solution(object):\n"
            "    def isPalindrome(self, s):\n"
            "        \"\"\"\n"
            "        :type s: str\n"
            "        :rtype: str\n"
            "        \"\"\"\n"
            "        # TODO: return 'YES' or 'NO'\n"
            "        pass\n"
            "\n"
            "def main():\n"
            "    s = input().strip()\n"
            "    sol = Solution()\n"
            "    print(sol.isPalindrome(s))\n"
            "\n"
            "if __name__ == '__main__':\n"
            "    main()\n"
        ),
        "samples": [{"input": "racecar\n", "output": "YES\n"}],
    },
    {
        "problem_id": "dp_easy_1",
        "title": "Fibonacci (DP)",
        "description": "Compute the n-th Fibonacci number (0-indexed: fib(0)=0, fib(1)=1).",
        "difficulty": "Easy",
        "topic": "Dynamic Programming",
        "starter_code": (
            "class Solution(object):\n"
            "    def fib(self, n):\n"
            "        \"\"\"\n"
            "        :type n: int\n"
            "        :rtype: int\n"
            "        \"\"\"\n"
            "        # TODO: return n-th fibonacci number\n"
            "        pass\n"
            "\n"
            "def main():\n"
            "    n = int(input().strip())\n"
            "    sol = Solution()\n"
            "    print(sol.fib(n))\n"
            "\n"
            "if __name__ == '__main__':\n"
            "    main()\n"
        ),
        "samples": [{"input": "5\n", "output": "5\n"}],
    },
    {
        "problem_id": "dp_hard_1",
        "title": "Longest Increasing Subsequence",
        "description": "Given an integer array, return the length of the longest increasing subsequence.",
        "difficulty": "Hard",
        "topic": "Dynamic Programming",
        "starter_code": (
            "class Solution(object):\n"
            "    def lisLength(self, arr):\n"
            "        \"\"\"\n"
            "        :type arr: List[int]\n"
            "        :rtype: int\n"
            "        \"\"\"\n"
            "        # TODO: return LIS length\n"
            "        pass\n"
            "\n"
            "def main():\n"
            "    n = int(input().strip())\n"
            "    arr = list(map(int, input().split()))\n"
            "    sol = Solution()\n"
            "    print(sol.lisLength(arr))\n"
            "\n"
            "if __name__ == '__main__':\n"
            "    main()\n"
        ),
        "samples": [{"input": "8\n10 9 2 5 3 7 101 18\n", "output": "4\n"}],
    },
]

CODING_TESTS = {
    "array_easy_1": [
        {"input": "5\n1 5 3 2 4\n", "output": "5\n"},
        {"input": "3\n-1 -2 -3\n", "output": "-1\n"},
        {"input": "4\n10 10 10 10\n", "output": "10\n"},
        {"input": "1\n7\n", "output": "7\n"},
        {"input": "6\n0 1 2 3 4 5\n", "output": "5\n"},
    ],
    "array_medium_1": [
        {"input": "4\n10 5 8 20\n", "output": "10\n"},
        {"input": "5\n1 2 3 4 5\n", "output": "4\n"},
        {"input": "3\n7 7 7\n", "output": "7\n"},
        {"input": "6\n-1 -2 -3 -4 -5 -6\n", "output": "-2\n"},
        {"input": "1\n42\n", "output": "42\n"},
    ],
    "string_easy_1": [
        {"input": "hello\n", "output": "olleh\n"},
        {"input": "abba\n", "output": "abba\n"},
        {"input": "a\n", "output": "a\n"},
        {"input": "race car\n", "output": "rac ecar\n"},
        {"input": "CodeChef\n", "output": "fehCedoC\n"},
    ],
    "string_medium_1": [
        {"input": "racecar\n", "output": "YES\n"},
        {"input": "abba\n", "output": "YES\n"},
        {"input": "abc\n", "output": "NO\n"},
        {"input": "a\n", "output": "YES\n"},
        {"input": "abca\n", "output": "NO\n"},
    ],
    "dp_easy_1": [
        {"input": "0\n", "output": "0\n"},
        {"input": "1\n", "output": "1\n"},
        {"input": "5\n", "output": "5\n"},
        {"input": "7\n", "output": "13\n"},
        {"input": "10\n", "output": "55\n"},
    ],
    "dp_hard_1": [
        {"input": "8\n10 9 2 5 3 7 101 18\n", "output": "4\n"},
        {"input": "1\n5\n", "output": "1\n"},
        {"input": "5\n5 4 3 2 1\n", "output": "1\n"},
        {"input": "6\n1 2 3 4 5 6\n", "output": "6\n"},
        {"input": "6\n3 1 2 1 8 5\n", "output": "3\n"},
    ],
}

CODING_PROBLEM_BY_ID = {p["problem_id"]: p for p in CODING_PROBLEMS}

COMPANY_CODING_PROBLEM = {
    "TCS": "array_easy_1",
    "Infosys": "string_easy_1",
    "Amazon": "array_medium_1",
    "Google": "dp_easy_1",
    "Accenture": "string_medium_1",
}


def current_user():
    if "user_id" in session:
        return users_col.find_one({"_id": ObjectId(session["user_id"])})
    return None


def login_required(f):
    from functools import wraps

    @wraps(f)
    def wrapper(*args, **kwargs):
        if not current_user():
            return redirect(url_for("login"))
        return f(*args, **kwargs)

    return wrapper


def admin_required(f):
    from functools import wraps

    @wraps(f)
    def wrapper(*args, **kwargs):
        if not current_user():
            return redirect(url_for("login"))
        if not session.get("is_admin"):
            return redirect(url_for("dashboard"))
        return f(*args, **kwargs)

    return wrapper


def update_user_scores(
    user_id,
    coding_delta=0,
    aptitude_delta=0,
    communication_delta=0,
    interview_delta=0,
    increment_streak=False,
):
    scores = user_scores_col.find_one({"user_id": user_id})
    if not scores:
        scores = {
            "user_id": user_id,
            "coding_score": 0,
            "aptitude_score": 0,
            "communication_score": 0,
            "interview_score": 0,
            "streak": 0,
        }

    scores["coding_score"] += coding_delta
    scores["aptitude_score"] += aptitude_delta
    scores["communication_score"] += communication_delta
    scores["interview_score"] += interview_delta

    if "streak" not in scores:
        scores["streak"] = 0
    if increment_streak:
        today = __import__("datetime").datetime.utcnow().date().isoformat()
        last_date = scores.get("last_streak_date")
        if last_date != today:
            scores["streak"] += 1
            scores["last_streak_date"] = today

    user_scores_col.update_one(
        {"user_id": user_id},
        {"$set": scores},
        upsert=True,
    )


@app.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "").strip()

        if not username or not email or not password:
            return render_template("signup.html", error="All fields are required.")

        if users_col.find_one({"email": email}):
            return render_template("signup.html", error="Email already registered.")

        hashed = generate_password_hash(password)
        result = users_col.insert_one(
            {
                "username": username,
                "email": email,
                "password": hashed,
                "created_at": __import__("datetime").datetime.utcnow(),
            }
        )

        session["user_id"] = str(result.inserted_id)
        return redirect(url_for("dashboard"))

    return render_template("signup.html")


# Admin credentials (treated as admin when logging in)
ADMIN_EMAIL = "assistant@gmail.com"
ADMIN_PASSWORD_PLAIN = "Assistant@24"

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "").strip()

        # Check admin credentials first (no DB lookup required for this specific user)
        if email == ADMIN_EMAIL and password == ADMIN_PASSWORD_PLAIN:
            user = users_col.find_one({"email": email})
            if not user:
                hashed = generate_password_hash(password)
                result = users_col.insert_one({
                    "username": "Admin",
                    "email": email,
                    "password": hashed,
                    "role": "admin",
                    "created_at": __import__("datetime").datetime.utcnow(),
                })
                session["user_id"] = str(result.inserted_id)
                session["is_admin"] = True
            else:
                users_col.update_one({"_id": user["_id"]}, {"$set": {"role": "admin"}})
                session["user_id"] = str(user["_id"])
                session["is_admin"] = True
            flash("Login successful! Welcome back.")
            return redirect(url_for("dashboard"))

        user = users_col.find_one({"email": email})
        if not user or not check_password_hash(user["password"], password):
            return render_template("login.html", error="Invalid email or password.")

        session["user_id"] = str(user["_id"])
        session["is_admin"] = bool(user.get("role") == "admin")
        flash("Login successful! Welcome back.")
        return redirect(url_for("dashboard"))

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


@app.route("/")
def home():
    if current_user():
        return redirect(url_for("dashboard"))
    return redirect(url_for("login"))


@app.route("/subscription")
def subscription():
    """Subscription plans page (visible to all)."""
    return render_template("subscription.html")


def _study_plan_today(user_id):
    """Return daily_goal, solved_today, pending, solved_today_details for the study plan indicator."""
    from datetime import datetime, timedelta
    now = datetime.utcnow()
    today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
    today_end = today_start + timedelta(days=1)
    uid = str(user_id)
    scores_doc = user_scores_col.find_one({"user_id": uid}) or {}
    daily_goal = int(scores_doc.get("daily_goal") or 5)

    details = []
    # Coding: distinct problems solved today
    coding_today = list(submissions_col.find({
        "user_id": uid,
        "score": {"$gt": 0},
        "timestamp": {"$gte": today_start, "$lt": today_end},
    }))
    seen_coding = set()
    for s in coding_today:
        pid = s.get("problem_id")
        if pid and pid not in seen_coding:
            seen_coding.add(pid)
            prob = CODING_PROBLEM_BY_ID.get(pid)
            details.append({
                "type": "coding",
                "problem_id": pid,
                "title": prob.get("title", pid) if prob else pid,
                "topic": prob.get("topic", "") if prob else "",
            })
    # Competition: distinct (competition_id, question_id) correct today
    comp_today = list(competition_submissions_col.find({
        "user_id": uid,
        "result": "correct",
        "submission_time": {"$gte": today_start, "$lt": today_end},
    }))
    seen_comp = set()
    for s in comp_today:
        cid = s.get("competition_id")
        qid = s.get("question_id")
        key = (cid, qid)
        if key not in seen_comp:
            seen_comp.add(key)
            comp = competitions_col.find_one({"_id": ObjectId(cid)}) if cid else None
            ctitle = comp.get("title", cid) if comp else cid
            qtitle = ""
            if comp and comp.get("questions"):
                for q in comp["questions"]:
                    if str(q.get("question_id")) == str(qid):
                        qtitle = q.get("title", qid)
                        break
            if not qtitle:
                qtitle = "Question " + str(qid)
            details.append({
                "type": "competition",
                "competition_id": cid,
                "competition_title": ctitle,
                "question_id": qid,
                "title": qtitle,
            })
    solved_today = len(details)
    pending = max(0, daily_goal - solved_today)
    return daily_goal, solved_today, pending, details


def _validate_daily_goal(value):
    """Return daily_goal as int between 1 and 50, or None if invalid."""
    try:
        n = int(value)
        return n if 1 <= n <= 50 else None
    except (TypeError, ValueError):
        return None


@app.route("/dashboard", methods=["GET", "POST"])
@login_required
def dashboard():
    user = current_user()
    if request.method == "POST" and request.form.get("update_daily_goal"):
        daily_goal_val = _validate_daily_goal(request.form.get("daily_goal"))
        if daily_goal_val is not None:
            user_scores_col.update_one(
                {"user_id": str(user["_id"])},
                {"$set": {"daily_goal": daily_goal_val}},
                upsert=True,
            )
        return redirect(url_for("dashboard"))
    is_admin = session.get("is_admin", False)
    scores = user_scores_col.find_one({"user_id": str(user["_id"])}) or {
        "coding_score": 0,
        "aptitude_score": 0,
        "communication_score": 0,
        "interview_score": 0,
        "streak": 0,
    }
    daily_goal, solved_today, pending, solved_today_details = _study_plan_today(user["_id"])
    return render_template(
        "dashboard.html",
        user=user,
        scores=scores,
        is_admin=is_admin,
        study_plan={
            "daily_goal": daily_goal,
            "solved_today": solved_today,
            "pending": pending,
            "solved_today_details": solved_today_details,
        },
    )


# ---------- Competition helpers and routes ----------
def _competition_status(comp):
    """Return 'ongoing' | 'upcoming' | 'previous' based on current time vs start_time, end_time.
    Uses local time so it matches the datetime-local form (which sends user's local time)."""
    from datetime import datetime
    now = datetime.now()
    start = comp.get("start_time")
    end = comp.get("end_time")
    if isinstance(start, str):
        try:
            start = datetime.fromisoformat(start.replace("Z", "+00:00"))
        except Exception:
            start = now
    if isinstance(end, str):
        try:
            end = datetime.fromisoformat(end.replace("Z", "+00:00"))
        except Exception:
            end = now
    if not start or not end:
        return "previous"
    if now < start:
        return "upcoming"
    if now > end:
        return "previous"
    return "ongoing"


def _run_competition_code(code: str, stdin_text: str) -> tuple[str, str]:
    """Run user code with given stdin; return (stdout, stderr)."""
    if "import " in code:
        return "", "Use of 'import' is disabled."
    stdout_buffer = io.StringIO()
    err_text = ""
    try:
        orig_stdin = sys.stdin
        sys.stdin = io.StringIO(stdin_text or "")
        with contextlib.redirect_stdout(stdout_buffer):
            exec(code, {"__builtins__": __builtins__}, {})
    except Exception as e:
        err_text = str(e)
    finally:
        sys.stdin = orig_stdin
    return stdout_buffer.getvalue(), err_text


@app.route("/admin/add_competition", methods=["GET", "POST"])
@login_required
@admin_required
def add_competition():
    from datetime import datetime
    if request.method == "POST":
        title = request.form.get("title", "").strip()
        num_questions = int(request.form.get("num_questions") or 0)
        duration = int(request.form.get("duration") or 0)
        start_time_s = request.form.get("start_time", "").strip()
        end_time_s = request.form.get("end_time", "").strip()
        if not title or num_questions < 1 or duration < 1:
            return render_template("add_competition.html", error="Title, number of questions, and duration are required.")
        try:
            # datetime-local sends "2025-03-15T10:00" or "2025-03-15T10:00:00"
            start_time = datetime.fromisoformat(start_time_s.replace("Z", "")) if start_time_s else datetime.utcnow()
            end_time = datetime.fromisoformat(end_time_s.replace("Z", "")) if end_time_s else datetime.utcnow()
        except Exception:
            return render_template("add_competition.html", error="Invalid start/end time format. Use date and time picker.")
        questions = []
        for i in range(num_questions):
            # First sample (required)
            sample_cases = [{
                "input": request.form.get(f"q{i}_sample_input", "").strip(),
                "output": request.form.get(f"q{i}_sample_output", "").strip(),
            }]
            # Additional sample cases (visible to user)
            j = 1
            while request.form.get(f"q{i}_sample_{j}_input") is not None:
                inp = request.form.get(f"q{i}_sample_{j}_input", "").strip()
                out = request.form.get(f"q{i}_sample_{j}_output", "").strip()
                if inp or out:
                    sample_cases.append({"input": inp, "output": out})
                j += 1
            # Hidden test cases (not shown to user, used for judging)
            hidden_cases = []
            k = 0
            while request.form.get(f"q{i}_hidden_{k}_input") is not None:
                inp = request.form.get(f"q{i}_hidden_{k}_input", "").strip()
                out = request.form.get(f"q{i}_hidden_{k}_output", "").strip()
                if inp or out:
                    hidden_cases.append({"input": inp, "output": out})
                k += 1
            q = {
                "question_id": str(i + 1),
                "title": request.form.get(f"q{i}_title", "").strip(),
                "problem_description": request.form.get(f"q{i}_problem_description", "").strip(),
                "input_format": request.form.get(f"q{i}_input_format", "").strip(),
                "output_format": request.form.get(f"q{i}_output_format", "").strip(),
                "constraints": request.form.get(f"q{i}_constraints", "").strip(),
                "sample_input": sample_cases[0]["input"] if sample_cases else "",
                "sample_output": sample_cases[0]["output"] if sample_cases else "",
                "sample_cases": sample_cases,
                "hidden_cases": hidden_cases,
                "difficulty": request.form.get(f"q{i}_difficulty", "Easy").strip() or "Easy",
            }
            questions.append(q)
        doc = {
            "title": title,
            "num_questions": num_questions,
            "duration": duration,
            "start_time": start_time,
            "end_time": end_time,
            "questions": questions,
            "created_at": datetime.utcnow(),
        }
        comp_id = competitions_col.insert_one(doc).inserted_id
        return redirect(url_for("competition_analytics"))
    return render_template("add_competition.html")


@app.route("/admin/competitions/analytics")
@login_required
@admin_required
def competition_analytics():
    comps = list(competitions_col.find().sort("created_at", -1))
    analytics = []
    for c in comps:
        cid = str(c["_id"])
        participants = competition_submissions_col.distinct("user_id", {"competition_id": cid})
        total_participants = len(participants)
        total_submissions = competition_submissions_col.count_documents({"competition_id": cid})
        correct_submissions = competition_submissions_col.find({"competition_id": cid, "result": "correct"})
        solved_per_user = {}
        for s in correct_submissions:
            uid = s.get("user_id")
            qid = s.get("question_id")
            if uid not in solved_per_user:
                solved_per_user[uid] = set()
            solved_per_user[uid].add(qid)
        questions_solved = sum(len(s) for s in solved_per_user.values())
        # Leaderboard: by problems solved (desc), then by fastest total time (asc)
        user_stats = []
        for uid in participants:
            corrects = list(competition_submissions_col.find({"competition_id": cid, "user_id": uid, "result": "correct"}))
            num_solved = len(set(s["question_id"] for s in corrects))
            # Fastest submission time: min submission_time for first correct per question, then sum or use last correct
            first_correct_times = {}
            for s in corrects:
                qid = s.get("question_id")
                t = s.get("submission_time")
                if qid not in first_correct_times or (t and (first_correct_times[qid] is None or t < first_correct_times[qid])):
                    first_correct_times[qid] = t
            total_time_sec = 0
            start_time = c.get("start_time")
            if start_time:
                for qid, sub_t in first_correct_times.items():
                    if sub_t:
                        delta = (sub_t - start_time).total_seconds() if hasattr(sub_t, "total_seconds") else 0
                        total_time_sec += delta
            user_stats.append({"user_id": uid, "num_solved": num_solved, "total_time_sec": total_time_sec})
        user_stats.sort(key=lambda x: (-x["num_solved"], x["total_time_sec"]))
        leaderboard = []
        for rank, us in enumerate(user_stats, 1):
            u = users_col.find_one({"_id": ObjectId(us["user_id"])})
            leaderboard.append({
                "rank": rank,
                "username": (u.get("username") or u.get("email") or us["user_id"]) if u else us["user_id"],
                "num_solved": us["num_solved"],
                "total_time_sec": round(us["total_time_sec"], 2),
            })
        analytics.append({
            "competition_id": cid,
            "title": c.get("title", ""),
            "total_participants": total_participants,
            "total_submissions": total_submissions,
            "questions_solved": questions_solved,
            "leaderboard": leaderboard,
            "status": _competition_status(c),
        })
    return render_template("competition_analytics.html", analytics=analytics)


@app.route("/compete")
@login_required
def compete():
    user = current_user()
    user_id = str(user["_id"])
    comps = list(competitions_col.find())
    ongoing = [c for c in comps if _competition_status(c) == "ongoing"]
    upcoming = [c for c in comps if _competition_status(c) == "upcoming"]
    previous = [c for c in comps if _competition_status(c) == "previous"]
    # Which ongoing competitions has this user completed (solved all questions)?
    ongoing_completed_ids = set()
    for c in ongoing:
        cid = str(c["_id"])
        q_ids = {str(q.get("question_id")) for q in (c.get("questions") or [])}
        if not q_ids:
            continue
        correct_q = set(
            s["question_id"] for s in competition_submissions_col.find(
                {"competition_id": cid, "user_id": user_id, "result": "correct"}
            )
        )
        if q_ids and q_ids <= correct_q:
            ongoing_completed_ids.add(cid)
    return render_template(
        "compete.html",
        ongoing=ongoing,
        upcoming=upcoming,
        previous=previous,
        ongoing_completed_ids=ongoing_completed_ids,
    )


@app.route("/api/competition/<competition_id>/leaderboard")
@login_required
def api_competition_leaderboard(competition_id):
    """Return live leaderboard for a competition (ongoing or previous) as JSON."""
    comp = competitions_col.find_one({"_id": ObjectId(competition_id)})
    if not comp:
        return jsonify({"error": "Competition not found"}), 404
    cid = str(comp["_id"])
    participants = competition_submissions_col.distinct("user_id", {"competition_id": cid})
    correct_submissions = list(
        competition_submissions_col.find({"competition_id": cid, "result": "correct"})
    )
    solved_per_user = {}
    for s in correct_submissions:
        uid = s.get("user_id")
        qid = s.get("question_id")
        if uid not in solved_per_user:
            solved_per_user[uid] = set()
        solved_per_user[uid].add(qid)
    user_stats = []
    for uid in participants:
        corrects = list(
            competition_submissions_col.find(
                {"competition_id": cid, "user_id": uid, "result": "correct"}
            )
        )
        num_solved = len(set(s["question_id"] for s in corrects))
        first_correct_times = {}
        for s in corrects:
            qid = s.get("question_id")
            t = s.get("submission_time")
            if qid not in first_correct_times or (
                t
                and (
                    first_correct_times[qid] is None
                    or t < first_correct_times[qid]
                )
            ):
                first_correct_times[qid] = t
        total_time_sec = 0
        start_time = comp.get("start_time")
        if start_time:
            for qid, sub_t in first_correct_times.items():
                if sub_t:
                    try:
                        delta = (sub_t - start_time).total_seconds()
                        total_time_sec += delta
                    except (TypeError, AttributeError):
                        pass
        user_stats.append(
            {"user_id": uid, "num_solved": num_solved, "total_time_sec": total_time_sec}
        )
    user_stats.sort(key=lambda x: (-x["num_solved"], x["total_time_sec"]))
    leaderboard = []
    for rank, us in enumerate(user_stats, 1):
        u = users_col.find_one({"_id": ObjectId(us["user_id"])})
        name = (u.get("username") or u.get("email") or us["user_id"]) if u else us["user_id"]
        leaderboard.append({
            "rank": rank,
            "username": name,
            "num_solved": us["num_solved"],
            "total_time_sec": round(us["total_time_sec"], 2),
        })
    num_questions = len(comp.get("questions") or [])
    return jsonify({
        "competition_id": cid,
        "title": comp.get("title", ""),
        "num_questions": num_questions,
        "total_participants": len(participants),
        "leaderboard": leaderboard,
    })


@app.route("/api/competition/<competition_id>/discussion", methods=["GET", "POST"])
@login_required
def api_competition_discussion(competition_id):
    """GET: list messages (optional ?question_id=). POST: body { message, question_id? }."""
    comp = competitions_col.find_one({"_id": ObjectId(competition_id)})
    if not comp:
        return jsonify({"error": "Competition not found"}), 404
    from datetime import datetime

    if request.method == "POST":
        data = request.get_json() or {}
        message = (data.get("message") or "").strip()
        if not message or len(message) > 2000:
            return jsonify({"error": "Message required (max 2000 characters)"}), 400
        question_id = (data.get("question_id") or "").strip() or None
        user = current_user()
        doc = {
            "competition_id": competition_id,
            "question_id": question_id,
            "user_id": str(user["_id"]),
            "username": user.get("username") or user.get("email") or "User",
            "message": message,
            "created_at": datetime.now(),
        }
        ins = competition_discussions_col.insert_one(doc)
        return jsonify({
            "id": str(ins.inserted_id),
            "username": doc["username"],
            "message": doc["message"],
            "question_id": doc["question_id"],
            "created_at": doc["created_at"].isoformat(),
        })

    question_id = request.args.get("question_id", "").strip() or None
    query = {"competition_id": competition_id}
    if question_id:
        query["question_id"] = question_id
    messages = list(
        competition_discussions_col.find(query).sort("created_at", 1).limit(200)
    )
    out = []
    for m in messages:
        out.append({
            "id": str(m["_id"]),
            "user_id": m.get("user_id", ""),
            "username": m.get("username", ""),
            "message": m.get("message", ""),
            "question_id": m.get("question_id"),
            "created_at": m["created_at"].isoformat() if m.get("created_at") else None,
        })
    return jsonify({"messages": out})


def _serialize_competition(comp, hide_secret_cases=True):
    """Make competition JSON-serializable for template (ObjectId, datetime).
    If hide_secret_cases=True, do not send hidden_cases to client (for play page)."""
    from datetime import datetime
    c = dict(comp)
    c["_id"] = str(comp["_id"])
    for k in ("start_time", "end_time", "created_at"):
        if k in c and c[k] and hasattr(c[k], "isoformat"):
            c[k] = c[k].isoformat()
    if hide_secret_cases and "questions" in c:
        c["questions"] = []
        for q in comp.get("questions") or []:
            qc = dict(q)
            qc.pop("hidden_cases", None)  # never send hidden cases to client
            if "sample_cases" not in qc and ("sample_input" in qc or "sample_output" in qc):
                qc["sample_cases"] = [{"input": qc.get("sample_input", ""), "output": qc.get("sample_output", "")}]
            c["questions"].append(qc)
    return c


@app.route("/compete/<competition_id>")
@login_required
def competition_play(competition_id):
    comp = competitions_col.find_one({"_id": ObjectId(competition_id)})
    if not comp:
        return redirect(url_for("compete"))
    if _competition_status(comp) != "ongoing":
        return redirect(url_for("compete"))
    user = current_user()
    # Load user's submissions for this competition (latest per question)
    user_submissions = {}
    for s in competition_submissions_col.find({"user_id": str(user["_id"]), "competition_id": competition_id}).sort("submission_time", -1):
        qid = s.get("question_id")
        if qid not in user_submissions:
            user_submissions[qid] = {"code": s.get("submitted_code", ""), "result": s.get("result", ""), "language": s.get("language", "Python")}
    total_questions = len(comp.get("questions") or [])
    solved_count = sum(1 for qid, sub in user_submissions.items() if sub.get("result") == "correct")
    assessment_completed = total_questions > 0 and solved_count == total_questions
    return render_template(
        "competition_play.html",
        competition=_serialize_competition(comp),
        competition_id=competition_id,
        user_submissions=user_submissions,
        total_questions=total_questions,
        solved_count=solved_count,
        assessment_completed=assessment_completed,
        review_mode=False,
    )


@app.route("/compete/<competition_id>/review")
@login_required
def competition_review(competition_id):
    """View questions and your submissions for a previous (ended) competition (read-only)."""
    comp = competitions_col.find_one({"_id": ObjectId(competition_id)})
    if not comp:
        return redirect(url_for("compete"))
    if _competition_status(comp) != "previous":
        return redirect(url_for("compete"))
    user = current_user()
    user_submissions = {}
    for s in competition_submissions_col.find({"user_id": str(user["_id"]), "competition_id": competition_id}).sort("submission_time", -1):
        qid = s.get("question_id")
        if qid not in user_submissions:
            user_submissions[qid] = {"code": s.get("submitted_code", ""), "result": s.get("result", ""), "language": s.get("language", "Python")}
    total_questions = len(comp.get("questions") or [])
    solved_count = sum(1 for qid, sub in user_submissions.items() if sub.get("result") == "correct")
    assessment_completed = total_questions > 0 and solved_count == total_questions
    return render_template(
        "competition_play.html",
        competition=_serialize_competition(comp),
        competition_id=competition_id,
        user_submissions=user_submissions,
        total_questions=total_questions,
        solved_count=solved_count,
        assessment_completed=assessment_completed,
        review_mode=True,
    )


@app.route("/api/competition/submit", methods=["POST"])
@login_required
def api_competition_submit():
    user = current_user()
    data = request.get_json() or request.form
    competition_id = (data.get("competition_id") or "").strip()
    question_id = (data.get("question_id") or "").strip()
    code = (data.get("submitted_code") or data.get("code") or "").strip()
    language = (data.get("language") or "Python").strip()

    if not competition_id or not question_id:
        return jsonify({"error": "competition_id and question_id required"}), 400
    comp = competitions_col.find_one({"_id": ObjectId(competition_id)})
    if not comp:
        return jsonify({"error": "Competition not found"}), 404
    if _competition_status(comp) != "ongoing":
        return jsonify({"error": "Competition is not ongoing"}), 400

    questions = comp.get("questions") or []
    q = next((x for x in questions if str(x.get("question_id")) == str(question_id)), None)
    if not q:
        return jsonify({"error": "Question not found"}), 404

    # All test cases: sample_cases (visible) + hidden_cases (hidden from user)
    sample_cases = q.get("sample_cases") or []
    if not sample_cases and (q.get("sample_input") or q.get("sample_output")):
        sample_cases = [{"input": q.get("sample_input", ""), "output": q.get("sample_output", "")}]
    hidden_cases = q.get("hidden_cases") or []
    all_tests = sample_cases + hidden_cases
    if not all_tests:
        all_tests = [{"input": q.get("sample_input", ""), "output": q.get("sample_output", "")}]

    test_results = []
    passed = 0
    total = len(all_tests)
    out, err = "", ""
    for idx, tc in enumerate(all_tests):
        inp = tc.get("input", "")
        expected = (tc.get("output") or "").strip()
        out, err = _run_competition_code(code, inp)
        ok = not err and out.strip() == expected.strip()
        if ok:
            passed += 1
        if idx < len(sample_cases):
            label = f"Test case {idx + 1}"
        else:
            label = f"Hidden {idx - len(sample_cases) + 1}"
        test_results.append({"label": label, "status": "passed" if ok else "failed"})
    result = "correct" if (total > 0 and passed == total) else ("error" if total == 0 else "incorrect")

    now = __import__("datetime").datetime.utcnow()
    submission_doc = {
        "user_id": str(user["_id"]),
        "competition_id": competition_id,
        "question_id": question_id,
        "submitted_code": code,
        "language": language,
        "submission_time": now,
        "result": result,
    }
    sub_id = competition_submissions_col.insert_one(submission_doc).inserted_id
    # Count competition submission toward streak and daily activity
    update_user_scores(str(user["_id"]), increment_streak=True)
    return jsonify({
        "submission_id": str(sub_id),
        "result": result,
        "output": out,
        "error": err,
        "test_results": test_results,
    })


@app.route("/coding")
@login_required
def coding():
    user = current_user()
    problems = CODING_PROBLEMS
    topics = sorted(set(p["topic"] for p in problems))
    # Load latest saved code per problem for this user
    user_submissions = {}
    for s in submissions_col.find({"user_id": str(user["_id"])}):
        pid = s.get("problem_id")
        if pid:
            user_submissions[pid] = {
                "code": s.get("code", ""),
                "result": s.get("result", ""),
                "score": s.get("score", 0),
                "passed": s.get("passed", None),
                "total": s.get("total", None),
            }

    return render_template(
        "coding.html",
        problems=problems,
        topics=topics,
        user_submissions=user_submissions,
    )


@app.route("/submit_coding", methods=["POST"])
@login_required
def submit_coding():
    user = current_user()
    problem_id = request.form.get("problem_id")
    code = request.form.get("code", "")
    difficulty = request.form.get("difficulty", "Easy")
    topic = request.form.get("topic", "")

    if len(code.strip()) == 0:
        result = "incorrect"
        score = 0
    else:
        # Judge against hidden testcases for this problem
        tests = CODING_TESTS.get(problem_id, [])
        passed_count, total_count, _per_test = judge_python_code(code, tests)

        total_count = max(total_count, 1)
        result = "correct" if passed_count == total_count else "incorrect"

        # Award points only if all testcases pass
        base = {"Easy": 5, "Medium": 10, "Hard": 15}.get(difficulty, 5)
        score = base if result == "correct" else 0

    # Only award points up to the best score per problem (no infinite farming)
    existing = submissions_col.find_one(
        {"user_id": str(user["_id"]), "problem_id": problem_id}
    )

    now = __import__("datetime").datetime.utcnow()
    if existing:
        previous_score = existing.get("score", 0)
        delta = max(0, score - previous_score)
        submissions_col.update_one(
            {"_id": existing["_id"]},
            {
                "$set": {
                    "code": code,
                    "result": result,
                    "score": max(score, previous_score),
                    "passed": passed_count if len(code.strip()) > 0 else 0,
                    "total": total_count if len(code.strip()) > 0 else 0,
                    "timestamp": now,
                }
            },
        )
    else:
        previous_score = 0
        delta = score
        submissions_col.insert_one(
            {
                "user_id": str(user["_id"]),
                "problem_id": problem_id,
                "code": code,
                "result": result,
                "score": score,
                "passed": passed_count if len(code.strip()) > 0 else 0,
                "total": total_count if len(code.strip()) > 0 else 0,
                "timestamp": now,
            }
        )

    if delta > 0:
        update_user_scores(str(user["_id"]), coding_delta=delta, increment_streak=True)
    # Preserve UI state: return to same topic/problem after submit
    if topic:
        return redirect(url_for("coding", topic=topic, problem=problem_id))
    return redirect(url_for("coding", problem=problem_id))


def run_python_with_stdin(code: str, stdin_text: str) -> tuple[str, str]:
    stdout_buffer = io.StringIO()
    error_text = ""

    if "import " in code:
        return "", "Use of 'import' is disabled in this demo environment."

    try:
        local_ns = {}
        original_stdin = sys.stdin
        sys.stdin = io.StringIO(stdin_text or "")
        with contextlib.redirect_stdout(stdout_buffer):
            exec(code, {"__builtins__": __builtins__}, local_ns)
    except Exception as e:
        error_text = str(e)
    finally:
        sys.stdin = original_stdin

    return stdout_buffer.getvalue(), error_text


def _parse_stdin(problem_id: str, stdin_text: str):
    """
    Convert stdin to args for Solution.<method>.
    """
    raw = (stdin_text or "")
    lines = raw.splitlines()

    def _need_line(i):
        return lines[i].strip() if i < len(lines) else ""

    if problem_id in ("array_easy_1", "array_medium_1", "dp_hard_1"):
        n = int(_need_line(0))
        arr = list(map(int, _need_line(1).split())) if n > 0 else []
        return {"arr": arr}
    if problem_id in ("string_easy_1", "string_medium_1"):
        s = _need_line(0)
        return {"s": s}
    if problem_id == "dp_easy_1":
        n = int(_need_line(0))
        return {"n": n}
    raise ValueError("Unknown problem input format")


def _method_name(problem_id: str) -> str:
    return {
        "array_easy_1": "findMax",
        "array_medium_1": "secondLargest",
        "string_easy_1": "reverseString",
        "string_medium_1": "isPalindrome",
        "dp_easy_1": "fib",
        "dp_hard_1": "lisLength",
    }[problem_id]


def run_with_fallback(code: str, stdin_text: str, problem_id: str) -> tuple[str, str]:
    """
    Run user code. If it prints nothing but returns from Solution method,
    auto-call Solution.<method>(...) using stdin parsing and print the return.
    """
    stdout_buffer = io.StringIO()
    error_text = ""

    if "import " in code:
        return "", "Use of 'import' is disabled in this demo environment."

    local_ns = {}
    try:
        original_stdin = sys.stdin
        sys.stdin = io.StringIO(stdin_text or "")
        with contextlib.redirect_stdout(stdout_buffer):
            exec(code, {"__builtins__": __builtins__}, local_ns)
    except Exception as e:
        error_text = str(e)
    finally:
        sys.stdin = original_stdin

    out = stdout_buffer.getvalue()
    if error_text or out.strip():
        return out, error_text

    # Fallback: LeetCode-like return value evaluation
    try:
        Solution = local_ns.get("Solution")
        if Solution is None:
            return "", "No output. Define class Solution or print output in main()."
        inst = Solution()
        method = getattr(inst, _method_name(problem_id), None)
        if method is None:
            return "", f"No output. Define Solution.{_method_name(problem_id)} or print output in main()."
        args = _parse_stdin(problem_id, stdin_text)
        res = method(**args)
        return f"{res}\n", ""
    except Exception as e:
        return "", str(e)


def judge_python_code(code: str, tests: list[dict]) -> tuple[int, int, list[dict]]:
    """
    Returns (passed_count, total_count, per_test_results).
    per_test_results does NOT include hidden inputs/expected outputs.
    """
    if not tests:
        return 0, 0, []
    passed = 0
    total = len(tests)
    results = []
    # Infer problem_id from the first test mapping by looking up which list object is used.
    # We'll pass it in via caller instead; keep behavior by detecting from inputs not needed here.
    problem_id = None
    for pid, tlist in CODING_TESTS.items():
        if tests is tlist:
            problem_id = pid
            break

    for idx, t in enumerate(tests, start=1):
        test_input = t.get("input", "")
        expected_output = str(t.get("output", ""))
        out, err = run_with_fallback(code, test_input, problem_id or "")
        ok = (err == "") and (out.strip() == expected_output.strip())
        if ok:
            passed += 1
        results.append(
            {
                "index": idx,
                "passed": ok,
                "error": err,
                "input": test_input,
                "expected": expected_output,
                "actual": out,
            }
        )
    return passed, total, results


@app.route("/run_code", methods=["POST"])
@login_required
def run_code():
    """
    Run code using user-provided stdin (main reads input).
    """
    data = request.get_json() or {}
    code = data.get("code", "")
    stdin_text = data.get("stdin", "")
    problem_id = data.get("problem_id", "")
    out, err = run_with_fallback(code, stdin_text, problem_id)
    return jsonify({"output": out, "error": err})


@app.route("/judge_code", methods=["POST"])
@login_required
def judge_code():
    """
    Judge code against hidden testcases.
    Returns only pass/fail counts (no expected outputs).
    """
    data = request.get_json() or {}
    code = data.get("code", "")
    problem_id = data.get("problem_id", "")
    tests = CODING_TESTS.get(problem_id, [])

    if not tests:
        return jsonify({"error": "No tests configured for this problem."}), 400

    if "import " in code:
        return jsonify(
            {
                "summary": {"total": len(tests), "passed": 0, "failed": len(tests)},
                "failed_tests": list(range(1, len(tests) + 1)),
                "error": "Use of 'import' is disabled in this demo environment.",
            }
        )

    passed, total, results = judge_python_code(code, tests)
    summary = {"total": total, "passed": passed, "failed": total - passed}
    return jsonify({"summary": summary, "results": results})


@app.route("/aptitude", methods=["GET", "POST"])
@login_required
def aptitude():
    topics = ["Time and Work", "Probability", "Percentage", "Logical Reasoning"]
    return render_template("aptitude.html", topics=topics)


def generate_time_and_work_questions(n: int):
    """
    Generate up to n questions with varied patterns.
    Within the first 5 questions, each model is different.
    """
    qs = []
    for i in range(n):
        pattern = i % 5
        qid = f"tw{i+1}"

        if pattern == 0:
            # Workers-days scaling
            workers = random.randint(4, 15)
            days = random.randint(6, 15)
            more_workers = random.randint(workers + 1, workers + 10)
            new_days = max(1, int(round(workers * days / more_workers)))
            opts = [
                str(new_days),
                str(new_days + random.randint(1, 3)),
                str(max(1, new_days - random.randint(1, 3))),
                str(new_days + random.randint(4, 6)),
            ]
            answer = 0
            question = (
                f"If {workers} workers can complete a work in {days} days, "
                f"in how many days will {more_workers} workers complete it (same efficiency)?"
            )
        elif pattern == 1:
            # A and B together
            a_days = random.randint(6, 15)
            b_days = random.randint(8, 18)
            together = round((a_days * b_days) / (a_days + b_days), 1)
            base = together
            opts = [
                f"{base}",
                f"{round(base + 1,1)}",
                f"{round(max(1, base - 1),1)}",
                f"{round(base + 2,1)}",
            ]
            answer = 0
            question = (
                f"A alone can finish a work in {a_days} days and B alone in {b_days} days. "
                f"In how many days will they finish it together?"
            )
        elif pattern == 2:
            # Machines-items
            m1 = random.randint(3, 10)
            h1 = random.randint(3, 8)
            items1 = random.randint(100, 400)
            m2 = random.randint(m1 + 1, m1 + 6)
            h2 = random.randint(h1, h1 + 4)
            items2 = int(items1 * m2 * h2 / (m1 * h1))
            opts = [
                str(items2),
                str(items2 + random.randint(10, 40)),
                str(max(10, items2 - random.randint(10, 40))),
                str(items2 + random.randint(41, 80)),
            ]
            answer = 0
            question = (
                f"{m1} machines can produce {items1} items in {h1} hours. "
                f"How many items can {m2} similar machines produce in {h2} hours?"
            )
        elif pattern == 3:
            # Efficiency comparison
            a_days = random.randint(8, 15)
            b_days = random.randint(10, 20)
            eff_pct = round((b_days / a_days - 1) * 100, 1)
            opts = [
                f"{eff_pct}%",
                f"{round(eff_pct + random.uniform(2,5),1)}%",
                f"{round(max(1.0, eff_pct - random.uniform(2,5)),1)}%",
                f"{round(eff_pct + random.uniform(6,10),1)}%",
            ]
            answer = 0
            question = (
                f"A can finish a work in {a_days} days while B can finish it in {b_days} days. "
                f"By what percentage is A more efficient than B (approximately)?"
            )
        else:
            # Work remaining
            total_days = random.randint(8, 16)
            worked_days = random.randint(2, total_days - 3)
            remaining = total_days - worked_days
            opts = [
                str(remaining),
                str(remaining + random.randint(1, 3)),
                str(max(1, remaining - random.randint(1, 3))),
                str(remaining + random.randint(4, 6)),
            ]
            answer = 0
            question = (
                f"A can complete a work in {total_days} days. "
                f"After working alone for {worked_days} days, how many days are left to finish the work?"
            )

        qs.append(
            {
                "id": qid,
                "question": question,
                "options": opts,
                "answer": answer,
            }
        )
    return qs


def generate_probability_questions(n: int):
    from math import gcd

    qs = []
    for i in range(n):
        pattern = i % 3
        qid = f"pr{i+1}"

        if pattern == 0:
            # Bag of balls
            total = random.randint(4, 12)
            favorable = random.randint(1, total - 1)
            g = gcd(favorable, total)
            num = favorable // g
            den = total // g
            correct_frac = f"{num}/{den}"
            wrong1 = f"{max(1, num-1)}/{den}"
            wrong2 = f"{num}/{max(1, den-1)}"
            wrong3 = f"{min(num+1, den)}/{den}"
            opts = [correct_frac, wrong1, wrong2, wrong3]
            random.shuffle(opts)
            answer = opts.index(correct_frac)
            question = (
                f"A bag has {total} balls of which {favorable} are red. "
                f"If one ball is picked at random, what is the probability that it is red?"
            )
        elif pattern == 1:
            # Coin toss
            tosses = random.randint(2, 4)
            total_outcomes = 2 ** tosses
            no_head = 1
            atleast_one = total_outcomes - no_head
            g = gcd(atleast_one, total_outcomes)
            num = atleast_one // g
            den = total_outcomes // g
            correct_frac = f"{num}/{den}"
            wrong1 = f"{max(1, num-1)}/{den}"
            wrong2 = f"{num}/{max(1, den-1)}"
            wrong3 = f"{min(num+1,den)}/{den}"
            opts = [correct_frac, wrong1, wrong2, wrong3]
            random.shuffle(opts)
            answer = opts.index(correct_frac)
            question = (
                f"A fair coin is tossed {tosses} times. "
                f"What is the probability of getting at least one head?"
            )
        else:
            # Die roll
            die_faces = 6
            favorable = random.randint(1, 3)
            g = gcd(favorable, die_faces)
            num = favorable // g
            den = die_faces // g
            correct_frac = f"{num}/{den}"
            wrong1 = f"{max(1, num-1)}/{den}"
            wrong2 = f"{num}/{max(1, den-1)}"
            wrong3 = f"{min(num+1,den)}/{den}"
            opts = [correct_frac, wrong1, wrong2, wrong3]
            random.shuffle(opts)
            answer = opts.index(correct_frac)
            question = (
                f"A fair die is rolled once. "
                f"If there are {favorable} favourable outcomes, what is the probability of the event?"
            )

        qs.append(
            {
                "id": qid,
                "question": question,
                "options": opts,
                "answer": answer,
            }
        )
    return qs


def generate_percentage_questions(n: int):
    qs = []
    for i in range(n):
        pattern = i % 3
        qid = f"pc{i+1}"

        if pattern == 0:
            # Simple percentage of a number
            base = random.randint(100, 500)
            pct = random.choice([10, 12, 15, 20, 25])
            value = int(base * pct / 100)
            opts = [
                str(value),
                str(value + random.randint(5, 20)),
                str(max(1, value - random.randint(5, 20))),
                str(value + random.randint(21, 40)),
            ]
            answer = 0
            question = f"What is {pct}% of {base}?"
        elif pattern == 1:
            # Percentage increase
            original = random.randint(100, 500)
            pct = random.choice([10, 15, 20, 25])
            new = int(original * (1 + pct / 100))
            opts = [
                f"{pct}%",
                f"{pct + random.randint(5,10)}%",
                f"{max(1, pct - random.randint(5,10))}%",
                f"{pct + random.randint(11,15)}%",
            ]
            answer = 0
            question = f"A value increases from {original} to {new}. What is the percentage increase?"
        else:
            # Discount
            marked = random.randint(500, 1200)
            discount_pct = random.choice([10, 12, 15, 20])
            discount_val = int(marked * discount_pct / 100)
            opts = [
                str(discount_val),
                str(discount_val + random.randint(10, 40)),
                str(max(1, discount_val - random.randint(10, 40))),
                str(discount_val + random.randint(41,80)),
            ]
            answer = 0
            question = f"Marked price is {marked} with a discount of {discount_pct}%. What is the discount amount?"

        qs.append(
            {
                "id": qid,
                "question": question,
                "options": opts,
                "answer": answer,
            }
        )
    return qs


def generate_logical_questions(n: int):
    qs = []
    for i in range(n):
        pattern = i % 3
        qid = f"lr{i+1}"

        if pattern == 0:
            # Number series
            start = random.randint(2, 10)
            diff = random.randint(2, 6)
            a = start
            b = a + diff
            c = b + diff
            d = c + diff
            next_val = d + diff
            opts = [
                str(next_val),
                str(next_val + random.randint(1, 3)),
                str(next_val - random.randint(1, 3)),
                str(next_val + random.randint(4, 6)),
            ]
            answer = 0
            question = f"Find the next number in the series: {a}, {b}, {c}, {d}, ?"
        elif pattern == 1:
            # Odd one out
            fruits = ["Apple", "Mango", "Banana", "Carrot"]
            random.shuffle(fruits)
            correct_idx = fruits.index("Carrot")
            opts = fruits
            answer = correct_idx
            question = "Find the odd one out:"
        else:
            # Simple relation
            opts = ["Brother", "Sister", "Cousin", "Cannot be determined"]
            answer = 0
            question = "If A is the brother of B and B is the sister of C, then A is C's ____."

        qs.append(
            {
                "id": qid,
                "question": question,
                "options": opts,
                "answer": answer,
            }
        )
    return qs


def generate_aptitude_questions(topic: str, n: int):
    if topic == "Time and Work":
        return generate_time_and_work_questions(n)
    if topic == "Probability":
        return generate_probability_questions(n)
    if topic == "Percentage":
        return generate_percentage_questions(n)
    if topic == "Logical Reasoning":
        return generate_logical_questions(n)
    return []


MOCK_APTITUDE_QUESTIONS = [
    {
        "id": "q1",
        "topic": "Probability",
        "question": "A bag contains 3 red balls and 5 blue balls. What is the probability of drawing a red ball?",
        "options": ["3/8", "5/8", "1/2", "2/3"],
        "answer": 0,
    },
    {
        "id": "q2",
        "topic": "Time and Work",
        "question": "A can finish a work in 10 days and B can finish it in 15 days. In how many days will they finish it together?",
        "options": ["6 days", "5 days", "8 days", "12.5 days"],
        "answer": 0,
    },
    {
        "id": "q3",
        "topic": "Logical Reasoning",
        "question": "Find the next number in the series: 3, 6, 12, 24, ?",
        "options": ["36", "48", "46", "30"],
        "answer": 1,
    },
    {
        "id": "q4",
        "topic": "Percentage",
        "question": "A student's score increases from 60 to 75. What is the percentage increase?",
        "options": ["15%", "20%", "25%", "12.5%"],
        "answer": 2,
    },
    {
        "id": "q5",
        "topic": "Probability",
        "question": "A fair die is rolled once. What is the probability of getting an even number?",
        "options": ["1/6", "1/3", "1/2", "2/3"],
        "answer": 2,
    },
]


MOCK_HR_QUESTIONS = [
    {
        "id": "hr_mock_1",
        "text": "Tell me about yourself.",
        "keywords": ["experience", "project", "skills", "background"],
    },
    {
        "id": "hr_mock_2",
        "text": "Why do you want to work at this company?",
        "keywords": ["company", "culture", "role", "mission", "values"],
    },
    {
        "id": "hr_mock_3",
        "text": "What are your strengths?",
        "keywords": ["strength", "skill", "team", "problem", "lead"],
    },
]


@app.route("/api/aptitude/start", methods=["POST"])
@login_required
def aptitude_start():
    user = current_user()
    data = request.get_json() or {}
    topic = (data.get("topic") or "").strip()
    num_questions = int(data.get("num_questions") or 5)
    time_limit = int(data.get("time_limit") or 60)

    if topic not in ["Time and Work", "Probability", "Percentage", "Logical Reasoning"]:
        return jsonify({"error": "Invalid topic"}), 400

    num_questions = max(1, min(num_questions, 50))
    time_limit = max(10, min(time_limit, 3600))

    selected = generate_aptitude_questions(topic, num_questions)

    quiz_doc = {
        "user_id": str(user["_id"]),
        "topic": topic,
        "num_questions": num_questions,
        "time_limit": time_limit,
        "started_at": __import__("datetime").datetime.utcnow(),
        "questions": selected,  # includes answers, server-side
        "submitted": False,
    }
    res = aptitude_quizzes_col.insert_one(quiz_doc)

    # Send to client without correct answers
    client_questions = [
        {"id": q["id"], "question": q["question"], "options": q["options"]}
        for q in selected
    ]

    return jsonify(
        {
            "quiz_id": str(res.inserted_id),
            "topic": topic,
            "time_limit": time_limit,
            "questions": client_questions,
        }
    )


@app.route("/api/aptitude/submit", methods=["POST"])
@login_required
def aptitude_submit():
    user = current_user()
    data = request.get_json() or {}
    quiz_id = data.get("quiz_id")
    answers = data.get("answers") or {}

    if not quiz_id:
        return jsonify({"error": "Missing quiz_id"}), 400

    quiz = aptitude_quizzes_col.find_one({"_id": ObjectId(quiz_id), "user_id": str(user["_id"])})
    if not quiz:
        return jsonify({"error": "Quiz not found"}), 404

    if quiz.get("submitted"):
        return jsonify({"error": "Quiz already submitted"}), 400

    started_at = quiz.get("started_at")
    time_limit = int(quiz.get("time_limit") or 60)
    now = __import__("datetime").datetime.utcnow()
    elapsed = int((now - started_at).total_seconds()) if started_at else time_limit
    elapsed = max(0, elapsed)

    questions = quiz.get("questions") or []
    total = len(questions)
    correct = 0
    detailed = []

    for q in questions:
        qid = q["id"]
        correct_idx = int(q["answer"])
        user_idx = answers.get(qid, None)
        try:
            user_idx = int(user_idx) if user_idx is not None else None
        except Exception:
            user_idx = None

        ok = user_idx is not None and user_idx == correct_idx
        if ok:
            correct += 1

        detailed.append(
            {
                "id": qid,
                "question": q["question"],
                "options": q["options"],
                "user_answer": user_idx,
                "correct_answer": correct_idx,
                "passed": ok,
            }
        )

    wrong = total - correct

    # Score formula:
    # - accuracy part: correct/total * 100
    # - speed bonus: up to +20 if finished early; 0 if time exceeded
    accuracy = (correct / total) if total else 0
    remaining = max(0, time_limit - elapsed)
    speed_bonus = (remaining / time_limit) * 20 if time_limit > 0 else 0
    score = int(min(100, round(accuracy * 100 + speed_bonus)))

    aptitude_quizzes_col.update_one(
        {"_id": quiz["_id"]},
        {"$set": {"submitted": True, "submitted_at": now, "elapsed": elapsed, "correct": correct, "wrong": wrong, "score": score}},
    )

    aptitude_scores_col.insert_one(
        {
            "user_id": str(user["_id"]),
            "topic": quiz.get("topic"),
            "correct": correct,
            "wrong": wrong,
            "total": total,
            "time_limit": time_limit,
            "elapsed": elapsed,
            "score": score,
            "submitted_at": now,
        }
    )

    update_user_scores(str(user["_id"]), aptitude_delta=score, increment_streak=True)

    return jsonify(
        {
            "topic": quiz.get("topic"),
            "correct": correct,
            "wrong": wrong,
            "total": total,
            "time_limit": time_limit,
            "elapsed": elapsed,
            "score": score,
            "details": detailed,
        }
    )


def recompute_communication_score(user_id: str):
    """
    Recompute overall communication_score as average of all HR/email/GD scores.
    """
    docs = list(communication_practice_col.find({"user_id": user_id}))
    if not docs:
        return
    scores = [float(d.get("score", 0)) for d in docs if d.get("score") is not None]
    if not scores:
        return
    avg = sum(scores) / len(scores)
    user_scores_col.update_one(
        {"user_id": user_id},
        {
            "$set": {
                "communication_score": avg,
            }
        },
        upsert=True,
    )


def simple_text_score(text: str, keywords: list[str] | None = None) -> float:
    """
    Simple heuristic scoring 1-10 based on length, basic structure, and keyword hits.
    """
    if not text:
        return 1.0
    words = text.split()
    word_count = len(words)
    sentences = max(1, text.count(".") + text.count("!") + text.count("?"))

    # Length score
    if word_count < 30:
        length_score = 3
    elif word_count < 80:
        length_score = 7
    elif word_count < 150:
        length_score = 9
    else:
        length_score = 8

    # Clarity: more sentences but not extremely long ones
    avg_words_per_sentence = word_count / sentences
    if avg_words_per_sentence < 8:
        clarity_score = 5
    elif avg_words_per_sentence < 25:
        clarity_score = 8
    else:
        clarity_score = 6

    # Keyword relevance
    kw_score = 0
    if keywords:
        lower = text.lower()
        hits = sum(1 for k in keywords if k in lower)
        if hits == 0:
            kw_score = 4
        elif hits == 1:
            kw_score = 6
        elif hits == 2:
            kw_score = 8
        else:
            kw_score = 9
    else:
        kw_score = 6

    final = (length_score * 0.4) + (clarity_score * 0.3) + (kw_score * 0.3)
    return max(1.0, min(10.0, final))


@app.route("/api/communication/hr", methods=["POST"])
@login_required
def api_communication_hr():
    user = current_user()
    data = request.get_json() or {}
    qid = data.get("question_id")
    answer = data.get("answer", "").strip()

    hr_map = {
        "hr1": "Tell me about yourself.",
        "hr2": "Why should we hire you?",
        "hr3": "What are your strengths and weaknesses?",
        "hr4": "Describe a challenge you faced and how you overcame it.",
        "hr5": "Where do you see yourself in 5 years?",
    }
    question_text = hr_map.get(qid, "")

    if not question_text:
        return jsonify({"error": "Invalid question id"}), 400

    # Basic keyword sets
    kw_by_id = {
        "hr1": ["experience", "project", "skills", "background"],
        "hr2": ["skills", "fit", "contribute", "value"],
        "hr3": ["strength", "weakness", "improve"],
        "hr4": ["challenge", "problem", "resolved", "learned"],
        "hr5": ["years", "goal", "career", "future"],
    }
    keywords = kw_by_id.get(qid, [])
    score = simple_text_score(answer, keywords)

    communication_practice_col.insert_one(
        {
            "user_id": str(user["_id"]),
            "activity_type": "hr_question",
            "question_id": qid,
            "question": question_text,
            "answer": answer,
            "score": score,
            "timestamp": __import__("datetime").datetime.utcnow(),
        }
    )

    recompute_communication_score(str(user["_id"]))
    update_user_scores(str(user["_id"]), communication_delta=0, increment_streak=True)

    return jsonify({"score": score})


@app.route("/api/communication/email", methods=["POST"])
@login_required
def api_communication_email():
    user = current_user()
    data = request.get_json() or {}
    tid = data.get("task_id")
    text = data.get("answer", "").strip()

    task_map = {
        "em1": "Write an email requesting an internship.",
        "em2": "Write a follow-up email after an interview.",
        "em3": "Write a professional leave request email.",
    }
    task_text = task_map.get(tid, "")
    if not task_text:
        return jsonify({"error": "Invalid task id"}), 400

    lower = text.lower()
    has_greeting = any(g in lower for g in ["dear", "hello", "hi "])
    has_closing = any(c in lower for c in ["regards", "sincerely", "thank you", "thanks"])

    base_score = simple_text_score(text, ["intern", "position", "opportunity", "follow", "leave"])
    if has_greeting:
        base_score += 1
    if has_closing:
        base_score += 1
    score = max(1.0, min(10.0, base_score))

    communication_practice_col.insert_one(
        {
            "user_id": str(user["_id"]),
            "activity_type": "email",
            "task_id": tid,
            "task": task_text,
            "answer": text,
            "score": score,
            "timestamp": __import__("datetime").datetime.utcnow(),
        }
    )

    recompute_communication_score(str(user["_id"]))
    update_user_scores(str(user["_id"]), communication_delta=0, increment_streak=True)

    return jsonify({"score": score})


@app.route("/api/communication/gd", methods=["POST"])
@login_required
def api_communication_gd():
    user = current_user()
    data = request.get_json() or {}
    tid = data.get("topic_id")
    text = data.get("answer", "").strip()

    topics_map = {
        "gd1": "AI replacing human jobs",
        "gd2": "Work from home vs office",
        "gd3": "Social media impact on students",
    }
    topic_text = topics_map.get(tid, "")
    if not topic_text:
        return jsonify({"error": "Invalid topic id"}), 400

    kw = ["because", "however", "therefore", "on the other hand", "in conclusion"]
    score = simple_text_score(text, kw)

    communication_practice_col.insert_one(
        {
            "user_id": str(user["_id"]),
            "activity_type": "gd",
            "topic_id": tid,
            "topic": topic_text,
            "answer": text,
            "score": score,
            "timestamp": __import__("datetime").datetime.utcnow(),
        }
    )

    recompute_communication_score(str(user["_id"]))
    update_user_scores(str(user["_id"]), communication_delta=0, increment_streak=True)

    return jsonify({"score": score})


@app.route("/communication", methods=["GET"])
@login_required
def communication():
    hr_questions = [
        {"id": "hr1", "text": "Tell me about yourself."},
        {"id": "hr2", "text": "Why should we hire you?"},
        {"id": "hr3", "text": "What are your strengths and weaknesses?"},
        {"id": "hr4", "text": "Describe a challenge you faced and how you overcame it."},
        {"id": "hr5", "text": "Where do you see yourself in 5 years?"},
    ]

    email_tasks = [
        {"id": "em1", "text": "Write an email requesting an internship at a company you admire."},
        {"id": "em2", "text": "Write a follow-up email after a technical interview."},
        {"id": "em3", "text": "Write a professional leave request email to your manager."},
    ]

    gd_topics = [
        {"id": "gd1", "text": "AI replacing human jobs"},
        {"id": "gd2", "text": "Work from home vs office"},
        {"id": "gd3", "text": "Social media impact on students"},
    ]

    return render_template(
        "communication.html",
        hr_questions=hr_questions,
        email_tasks=email_tasks,
        gd_topics=gd_topics,
    )


@app.route("/profile", methods=["GET", "POST"])
@login_required
def profile():
    user = current_user()
    if request.method == "POST":
        full_name = request.form.get("full_name", "").strip()
        avatar_url = request.form.get("avatar_url", "").strip()
        github = request.form.get("github", "").strip()
        linkedin = request.form.get("linkedin", "").strip()
        role = request.form.get("role", "").strip()

        updates = {
            "full_name": full_name or user.get("full_name", ""),
            "avatar_url": avatar_url or user.get("avatar_url", ""),
            "github": github or user.get("github", ""),
            "linkedin": linkedin or user.get("linkedin", ""),
            "role": role or user.get("role", ""),
        }

        # Change password if fields provided
        current_pwd = request.form.get("current_password", "").strip()
        new_pwd = request.form.get("new_password", "").strip()
        confirm_pwd = request.form.get("confirm_password", "").strip()
        error = None

        if current_pwd or new_pwd or confirm_pwd:
            if not current_pwd or not new_pwd or not confirm_pwd:
                error = "Fill all password fields to change password."
            elif not check_password_hash(user["password"], current_pwd):
                error = "Current password is incorrect."
            elif new_pwd != confirm_pwd:
                error = "New passwords do not match."
            else:
                updates["password"] = generate_password_hash(new_pwd)

        users_col.update_one({"_id": user["_id"]}, {"$set": updates})
        user = users_col.find_one({"_id": user["_id"]})

        daily_goal_val = _validate_daily_goal(request.form.get("daily_goal"))
        if daily_goal_val is not None:
            user_scores_col.update_one(
                {"user_id": str(user["_id"])},
                {"$set": {"daily_goal": daily_goal_val}},
                upsert=True,
            )

        scores = user_scores_col.find_one({"user_id": str(user["_id"])}) or {
            "coding_score": 0,
            "aptitude_score": 0,
            "communication_score": 0,
            "interview_score": 0,
            "streak": 0,
        }

        # Simple aggregates (include competition: correct (comp, q) + submission count)
        solved_problems = len(
            {
                s["problem_id"]
                for s in submissions_col.find(
                    {"user_id": str(user["_id"]), "score": {"$gt": 0}}
                )
            }
        )
        comp_correct = competition_submissions_col.find(
            {"user_id": str(user["_id"]), "result": "correct"}
        )
        solved_problems += len(
            {(s["competition_id"], s["question_id"]) for s in comp_correct}
        )
        total_challenges = (
            submissions_col.count_documents({"user_id": str(user["_id"])})
            + aptitude_scores_col.count_documents({"user_id": str(user["_id"])})
            + communication_practice_col.count_documents({"user_id": str(user["_id"])})
            + competition_submissions_col.count_documents({"user_id": str(user["_id"])})
        )

        context = {
            "user": user,
            "scores": scores,
            "solved_problems": solved_problems,
            "total_challenges": total_challenges,
            "error": error,
        }
        return render_template("profile.html", **context)

    # GET
    user = current_user()
    scores = user_scores_col.find_one({"user_id": str(user["_id"])}) or {
        "coding_score": 0,
        "aptitude_score": 0,
        "communication_score": 0,
        "interview_score": 0,
        "streak": 0,
        "daily_goal": 5,
    }
    if scores.get("daily_goal") is None:
        scores["daily_goal"] = 5

    solved_problems = len(
        {
            s["problem_id"]
            for s in submissions_col.find(
                {"user_id": str(user["_id"]), "score": {"$gt": 0}}
            )
        }
    )
    comp_correct = competition_submissions_col.find(
        {"user_id": str(user["_id"]), "result": "correct"}
    )
    solved_problems += len(
        {(s["competition_id"], s["question_id"]) for s in comp_correct}
    )
    total_challenges = (
        submissions_col.count_documents({"user_id": str(user["_id"])})
        + aptitude_scores_col.count_documents({"user_id": str(user["_id"])})
        + communication_practice_col.count_documents({"user_id": str(user["_id"])})
        + competition_submissions_col.count_documents({"user_id": str(user["_id"])})
    )

    context = {
        "user": user,
        "scores": scores,
        "solved_problems": solved_problems,
        "total_challenges": total_challenges,
        "error": None,
    }
    return render_template("profile.html", **context)


@app.route("/progress", methods=["GET"])
@login_required
def progress():
    user = current_user()
    user_id = str(user["_id"])

    # Coding problems solved by difficulty (unique problems with score>0)
    solved = {
        s["problem_id"]
        for s in submissions_col.find({"user_id": user_id, "score": {"$gt": 0}})
    }
    coding_by_diff = {"Easy": 0, "Medium": 0, "Hard": 0}
    for pid in solved:
        prob = CODING_PROBLEM_BY_ID.get(pid)
        if not prob:
            continue
        diff = prob.get("difficulty", "Easy")
        if diff not in coding_by_diff:
            coding_by_diff[diff] = 0
        coding_by_diff[diff] += 1

    # Daily activity counts from multiple collections
    from datetime import datetime

    def _date_str(dt):
        if isinstance(dt, datetime):
            return dt.date().isoformat()
        return str(dt)

    activity = {}

    for s in submissions_col.find({"user_id": user_id}):
        ts = s.get("timestamp")
        if not ts:
            continue
        key = _date_str(ts)
        activity[key] = activity.get(key, 0) + 1

    for a in aptitude_scores_col.find({"user_id": user_id}):
        ts = a.get("submitted_at") or a.get("timestamp")
        if not ts and a.get("_id"):
            # Backward-compatibility: older docs may not have timestamps
            ts = a["_id"].generation_time
        if not ts:
            continue
        key = _date_str(ts)
        activity[key] = activity.get(key, 0) + 1

    for c in communication_practice_col.find({"user_id": user_id}):
        ts = c.get("timestamp")
        if not ts:
            continue
        key = _date_str(ts)
        activity[key] = activity.get(key, 0) + 1

    for m in mock_interview_results_col.find({"user_id": user_id}):
        ts = m.get("created_at")
        if not ts:
            continue
        key = _date_str(ts)
        activity[key] = activity.get(key, 0) + 1

    for s in competition_submissions_col.find({"user_id": user_id}):
        ts = s.get("submission_time")
        if not ts:
            continue
        key = _date_str(ts)
        activity[key] = activity.get(key, 0) + 1

    scores = user_scores_col.find_one({"user_id": user_id}) or {
        "coding_score": 0,
        "aptitude_score": 0,
        "communication_score": 0,
        "interview_score": 0,
        "streak": 0,
    }

    # Build month options for selector (last 12 months, newest first)
    from calendar import month_name
    now = datetime.utcnow()
    months_available = []
    for i in range(12):
        m, y = now.month - i, now.year
        while m < 1:
            m += 12
            y -= 1
        d = datetime(y, m, 1)
        months_available.append({
            "value": d.strftime("%Y-%m"),
            "label": f"{month_name[m]} {y}",
        })

    return render_template(
        "progress.html",
        user=user,
        scores=scores,
        coding_by_diff=coding_by_diff,
        activity=activity,
        months_available=months_available,
    )
@app.route("/interview", methods=["GET"])
@login_required
def interview():
    user = current_user()
    companies = ["TCS", "Infosys", "Amazon", "Google", "Accenture"]

    scores = user_scores_col.find_one({"user_id": str(user["_id"])}) or {
        "coding_score": 0,
        "aptitude_score": 0,
        "communication_score": 0,
        "interview_score": 0,
    }

    return render_template(
        "interview.html",
        user=user,
        companies=companies,
        aptitude_questions=MOCK_APTITUDE_QUESTIONS,
        hr_questions=MOCK_HR_QUESTIONS,
        communication_score=scores.get("communication_score", 0),
    )


@app.route("/api/mock_interview/start", methods=["POST"])
@login_required
def mock_interview_start():
    user = current_user()
    data = request.get_json() or {}
    company = (data.get("company") or "").strip()

    if company not in ["TCS", "Infosys", "Amazon", "Google", "Accenture"]:
        return jsonify({"error": "Invalid company selected"}), 400

    problem_id = COMPANY_CODING_PROBLEM.get(company, "array_easy_1")
    coding_problem = CODING_PROBLEM_BY_ID.get(problem_id, CODING_PROBLEM_BY_ID["array_easy_1"])

    now = __import__("datetime").datetime.utcnow()
    doc = {
        "user_id": str(user["_id"]),
        "company": company,
        "coding_problem_id": problem_id,
        "created_at": now,
        "date": now.date().isoformat(),
        "aptitude_score": 0,
        "coding_score": 0,
        "hr_score": 0,
        "interview_score": 0,
        "rounds": {},
    }
    res = mock_interview_results_col.insert_one(doc)

    return jsonify(
        {
            "interview_id": str(res.inserted_id),
            "coding_problem": {
                "problem_id": coding_problem["problem_id"],
                "title": coding_problem["title"],
                "description": coding_problem["description"],
                "starter_code": coding_problem.get("starter_code", ""),
                "samples": coding_problem.get("samples", []),
            },
        }
    )


@app.route("/api/mock_interview/aptitude", methods=["POST"])
@login_required
def mock_interview_aptitude():
    user = current_user()
    data = request.get_json() or {}
    interview_id = data.get("interview_id")
    answers = data.get("answers") or {}

    if not interview_id:
        return jsonify({"error": "Missing interview_id"}), 400

    doc = mock_interview_results_col.find_one(
        {"_id": ObjectId(interview_id), "user_id": str(user["_id"])}
    )
    if not doc:
        return jsonify({"error": "Interview session not found"}), 404

    total_questions = len(MOCK_APTITUDE_QUESTIONS)
    correct = 0
    detailed = []

    for q in MOCK_APTITUDE_QUESTIONS:
        qid = q["id"]
        correct_idx = int(q["answer"])
        user_idx = answers.get(qid, None)
        try:
            user_idx = int(user_idx) if user_idx is not None else None
        except Exception:
            user_idx = None

        ok = user_idx is not None and user_idx == correct_idx
        if ok:
            correct += 1

        detailed.append(
            {
                "id": qid,
                "question": q["question"],
                "options": q["options"],
                "user_answer": user_idx,
                "correct_answer": correct_idx,
                "passed": ok,
            }
        )

    aptitude_score = correct * 5

    mock_interview_results_col.update_one(
        {"_id": doc["_id"]},
        {
            "$set": {
                "aptitude_score": aptitude_score,
                "rounds.aptitude": {
                    "answers": detailed,
                    "correct": correct,
                    "total": total_questions,
                    "score": aptitude_score,
                },
            }
        },
    )

    return jsonify(
        {
            "aptitude_score": aptitude_score,
            "correct": correct,
            "total": total_questions,
        }
    )


@app.route("/api/mock_interview/coding", methods=["POST"])
@login_required
def mock_interview_coding():
    user = current_user()
    data = request.get_json() or {}
    interview_id = data.get("interview_id")
    language = (data.get("language") or "Python").strip()
    code = data.get("code", "")

    if not interview_id:
        return jsonify({"error": "Missing interview_id"}), 400

    doc = mock_interview_results_col.find_one(
        {"_id": ObjectId(interview_id), "user_id": str(user["_id"])}
    )
    if not doc:
        return jsonify({"error": "Interview session not found"}), 404

    problem_id = doc.get("coding_problem_id", "array_easy_1")
    passed = 0
    total = 0

    if language.lower() == "python" and code.strip():
        tests = CODING_TESTS.get(problem_id, [])
        passed, total, _results = judge_python_code(code, tests)
        total = max(total, 1)
        if passed == total:
            coding_score = 10
        elif passed > 0:
            coding_score = 5
        else:
            coding_score = 0
    elif code.strip():
        # For non-Python languages we store the code and award partial if not empty.
        coding_score = 5
    else:
        coding_score = 0

    mock_interview_results_col.update_one(
        {"_id": doc["_id"]},
        {
            "$set": {
                "coding_score": coding_score,
                "rounds.coding": {
                    "language": language,
                    "code": code,
                    "problem_id": problem_id,
                    "passed": passed,
                    "total": total,
                    "score": coding_score,
                },
            }
        },
    )

    return jsonify(
        {
            "coding_score": coding_score,
            "passed": passed,
            "total": total,
        }
    )


@app.route("/api/mock_interview/hr", methods=["POST"])
@login_required
def mock_interview_hr():
    user = current_user()
    data = request.get_json() or {}
    interview_id = data.get("interview_id")
    answers = data.get("answers") or {}

    if not interview_id:
        return jsonify({"error": "Missing interview_id"}), 400

    doc = mock_interview_results_col.find_one(
        {"_id": ObjectId(interview_id), "user_id": str(user["_id"])}
    )
    if not doc:
        return jsonify({"error": "Interview session not found"}), 404

    details = []
    scores = []
    for q in MOCK_HR_QUESTIONS:
        qid = q["id"]
        text = q["text"]
        kw = q.get("keywords", [])
        ans = (answers.get(qid) or "").strip()
        s = simple_text_score(ans, kw)
        scores.append(s)
        details.append(
            {
                "id": qid,
                "question": text,
                "answer": ans,
                "score": s,
            }
        )

    hr_score = float(sum(scores) / len(scores)) if scores else 0.0

    mock_interview_results_col.update_one(
        {"_id": doc["_id"]},
        {
            "$set": {
                "hr_score": hr_score,
                "rounds.hr": {
                    "responses": details,
                    "score": hr_score,
                },
            }
        },
    )

    return jsonify(
        {
            "hr_score": hr_score,
            "details": details,
        }
    )


@app.route("/api/mock_interview/finish", methods=["POST"])
@login_required
def mock_interview_finish():
    user = current_user()
    data = request.get_json() or {}
    interview_id = data.get("interview_id")

    if not interview_id:
        return jsonify({"error": "Missing interview_id"}), 400

    doc = mock_interview_results_col.find_one(
        {"_id": ObjectId(interview_id), "user_id": str(user["_id"])}
    )
    if not doc:
        return jsonify({"error": "Interview session not found"}), 404

    aptitude_score = float(doc.get("aptitude_score", 0))
    coding_score = float(doc.get("coding_score", 0))
    hr_score = float(doc.get("hr_score", 0))

    interview_score = (aptitude_score + coding_score + hr_score) / 3.0

    mock_interview_results_col.update_one(
        {"_id": doc["_id"]},
        {
            "$set": {
                "interview_score": interview_score,
            }
        },
    )

    update_user_scores(str(user["_id"]), interview_delta=interview_score, increment_streak=True)

    # Also return communication_score so frontend can call /predict.
    scores = user_scores_col.find_one({"user_id": str(user["_id"])}) or {
        "coding_score": 0,
        "aptitude_score": 0,
        "communication_score": 0,
        "interview_score": 0,
    }
    communication_score = float(scores.get("communication_score", 0))

    return jsonify(
        {
            "aptitude_score": aptitude_score,
            "coding_score": coding_score,
            "hr_score": hr_score,
            "interview_score": interview_score,
            "communication_score": communication_score,
        }
    )


@app.route("/predict", methods=["POST"])
@login_required
def predict():
    if request.is_json:
        data = request.get_json()
    else:
        data = request.form

    try:
        coding_score = float(data.get("coding_score", 0))
        aptitude_score = float(data.get("aptitude_score", 0))
        communication_score = float(data.get("communication_score", 0))
        interview_score = float(data.get("interview_score", 0))
    except ValueError:
        return jsonify({"error": "Invalid scores"}), 400

    features = [[coding_score, aptitude_score, communication_score, interview_score]]

    if model is None:
        avg_score = (coding_score + aptitude_score + communication_score + interview_score) / 4.0
        label = "Placement Ready" if avg_score >= 60 else "Needs Improvement"
        readiness_score = avg_score
        proba = avg_score / 100.0
    else:
        proba_placed = model.predict_proba(features)[0][1]
        pred_class = model.predict(features)[0]
        label = "Placement Ready" if pred_class == 1 else "Needs Improvement"
        readiness_score = round(proba_placed * 100, 2)
        proba = proba_placed

    weaknesses = []
    if coding_score < 60:
        weaknesses.append("Coding")
    if aptitude_score < 60:
        weaknesses.append("Aptitude")
    if communication_score < 60:
        weaknesses.append("Communication")
    if interview_score < 60:
        weaknesses.append("Interview")

    suggestions = []
    if "Coding" in weaknesses:
        suggestions.append("Increase coding practice on arrays, strings, and DP problems daily.")
    if "Aptitude" in weaknesses:
        suggestions.append("Practice time & work, probability, and reasoning questions with timers.")
    if "Communication" in weaknesses:
        suggestions.append("Practice HR questions, mock interviews, and group discussions.")
    if "Interview" in weaknesses:
        suggestions.append("Take more company-specific mock interviews and revise core CS topics.")
    if not suggestions:
        suggestions.append(
            "You are strong in all tracked skills. Maintain consistency and practice more mock interviews."
        )

    result = {
        "placement_label": label,
        "readiness_score": readiness_score,
        "probability": round(float(proba) * 100, 2),
        "weak_skills": weaknesses,
        "suggestions": suggestions,
    }

    if request.is_json:
        return jsonify(result)

    user = current_user()
    scores = user_scores_col.find_one({"user_id": str(user["_id"])})
    return render_template("dashboard.html", user=user, scores=scores, result=result)


if __name__ == "__main__":
    app.run(debug=True)


