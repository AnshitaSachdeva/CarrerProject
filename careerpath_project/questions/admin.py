# questionnaire/admin.py
from django.contrib import admin
from import_export.admin import ImportExportModelAdmin
from .models import Question

@admin.register(Question)
class QuestionAdmin(ImportExportModelAdmin):
    list_display = ("id", "text", "category")