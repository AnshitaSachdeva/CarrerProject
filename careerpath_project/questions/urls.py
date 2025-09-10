from django.urls import path
from . import views

urlpatterns = [
    path("question/<int:qid>/", views.get_question, name="get_question"),
    path("questions/", views.questions_page, name="questions_page"),
    
    path("save-answer/", views.save_answer, name="save_answer"),   # POST JSON
    path("finalize-test/", views.finalize_test, name="finalize_test"),  # POST

    path("completed/", views.completed_page, name="completed_page"),    # template
    path("report/", views.report_page, name="report_page"),             # template
    path("report-data/", views.report_data, name="report_data"),        # JSON
    path("jobs/", views.jobs_page, name="jobs_page"),
    path("fetch-jobs/", views.fetch_jobs, name="fetch_jobs"),

]