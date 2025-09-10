# app/views.py
import json
from django.http import JsonResponse
from django.shortcuts import render, get_object_or_404, redirect
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST
from .models import Question
import requests
from django.shortcuts import render
from django.http import JsonResponse


def questions_page(request):
    # Optionally reset session when starting
    # request.session.pop("answers", None)
    return render(request, "questions.html")

def get_question(request, qid):
    q = get_object_or_404(Question, id=qid)
    return JsonResponse({
        "id": q.id,
        "text": q.text,
        "options": ["Hate it", "Dislike it", "Neutral", "Like it", "Love it"],
        "next": {
            "Hate it": q.hate_next,
            "Dislike it": q.dislike_next,
            "Neutral": q.neutral_next,
            "Like it": q.like_next,
            "Love it": q.love_next,
        }
    })

@csrf_exempt
@require_POST
def save_answer(request):
    try:
        payload = json.loads(request.body.decode("utf-8"))
    except Exception:
        return JsonResponse({"status": "error", "message": "Invalid JSON"}, status=400)

    qid = payload.get("question_id")
    choice = payload.get("choice")
    if qid is None or choice is None:
        return JsonResponse({"status": "error", "message": "Missing fields"}, status=400)

    question = get_object_or_404(Question, id=int(qid))
    category = question.category or "General"

    answers = request.session.get("answers", [])
    answers.append({"qid": str(qid), "choice": choice, "category": category})
    request.session["answers"] = answers
    request.session.modified = True
    return JsonResponse({"status": "success"})

def _compute_report(answers):
    choices_list = ["Hate it", "Dislike it", "Neutral", "Like it", "Love it"]
    weights = {"Hate it": 1, "Dislike it": 2, "Neutral": 3, "Like it": 4, "Love it": 5}

    counts_by_cat = {}
    for a in answers:
        cat = a.get("category", "General")
        counts_by_cat.setdefault(cat, {k: 0 for k in choices_list})
        ch = a.get("choice")
        if ch in counts_by_cat[cat]:
            counts_by_cat[cat][ch] += 1

    report = {}
    for cat, counts in counts_by_cat.items():
        total_items = sum(counts.values())
        if total_items == 0:
            report[cat] = 0.0
        else:
            total_score = sum(weights[ch] * cnt for ch, cnt in counts.items())
            percent = round((total_score / (5 * total_items)) * 100, 2)
            report[cat] = percent
    return report, counts_by_cat

@csrf_exempt
@require_POST
def finalize_test(request):
    """
    Sirf yaha par report compute karo aur session me store karo.
    UI flow: last question -> redirect /completed/ (not here)
    completion page par 'Submit' click -> POST /finalize-test/ -> popup -> buttons
    """
    answers = request.session.get("answers", [])
    if not answers:
        return JsonResponse({"status": "error", "message": "No answers"}, status=400)

    report, counts = _compute_report(answers)
    request.session["final_report"] = report
    request.session["final_counts"] = counts
    request.session["jobs_source"] = "quiz"
    request.session.modified = True
    return JsonResponse({"status": "success"})

def completed_page(request):
    # Ye creative completion/animation page render karega
    return render(request, "completed.html")

def report_page(request):
    # Static/templated report page (data ajax se aayega)
    return render(request, "report.html")

def report_data(request):
    report = request.session.get("final_report")
    counts = request.session.get("final_counts")
    if not report:
        return JsonResponse({"status": "error", "message": "Report not ready"}, status=400)
    return JsonResponse({"status": "success", "report": report, "counts": counts})

def jobs_page(request):
    jobs_source = request.session.get("jobs_source", "quiz")  # default quiz
    return render(request, "jobs.html", {"jobs_source": jobs_source})

from django.contrib.auth.decorators import login_required

# @login_required
@login_required
def fetch_jobs(request):
    user = request.user
    jobs_source = request.session.get("jobs_source")  # quiz or skills

    if jobs_source == "skills":
        user_skills = getattr(user, "user_skills", None)
        if not user_skills or not user_skills.exists():
            return JsonResponse({"status": "error", "message": "No skills selected"}, status=400)
        # You can extend this to use multiple skills instead of just first
        top_skill = user_skills.first().Skill_Name

    elif jobs_source == "quiz":
        report = request.session.get("final_report", {})
        if not report:
            return JsonResponse({"status": "error", "message": "No quiz report available"}, status=400)
        top_skill = max(report, key=report.get)

    else:
        return JsonResponse({"status": "error", "message": "No jobs source defined"}, status=400)

    # Map skills/quiz categories to job keywords
    skill_to_keyword = {
        "Data Analytics": "data analyst",
        "Business": "business analyst",
        "IT": "software developer",
        "Communication": "communication specialist",
        "Arts/Creative": "designer",
        "Leadership": "project manager",
    }
    keyword = skill_to_keyword.get(top_skill, top_skill)

    # Fetch jobs from Remotive API
    url = f"https://remotive.com/api/remote-jobs?search={keyword}"
    response = requests.get(url)
    jobs = response.json().get("jobs", [])[:10]

    return JsonResponse({
        "status": "success",
        "source": jobs_source,
        "top_skill": top_skill,
        "jobs": jobs
    })