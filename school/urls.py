from django.urls import path
from . import views

app_name = "school"

urlpatterns = [
    path("", views.home, name="home"),
    path("courses/", views.course_list, name="course_list"),
    path("students/dashboard/", views.student_dashboard, name="student_dashboard"),
    path("teachers/dashboard/", views.teacher_dashboard, name="teacher_dashboard"),
    path("enroll/<int:course_id>/", views.enroll_course, name="enroll_course"),
]
