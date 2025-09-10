from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path("login/",views.login_view,name="loginPage"),
    path("signup/",views.signup_view,name="signup"),
    path("logout/",views.logout_view,name="logout"),
    path("dashboard/",views.dashboard_page,name="dashboard_page"),
    path("contact/",views.contact_us,name="contactUs"),
    path("help_center", views.help_page, name="help_center"),
    path("submit_skills/", views.submit_skills, name = "submit_skills")
]
