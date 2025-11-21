from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from .models import Course, Student, Teacher, Enrollment
from django.contrib import messages

def home(request):
    # simple home; direct to dashboards if logged in
    if request.user.is_authenticated:
        # naive redirect: if user has student profile -> student dashboard, elif teacher -> teacher dashboard
        try:
            if hasattr(request.user, "student"):
                return redirect("school:student_dashboard")
        except:
            pass
        try:
            if hasattr(request.user, "teacher"):
                return redirect("school:teacher_dashboard")
        except:
            pass
    return render(request, "school/home.html")

def course_list(request):
    courses = Course.objects.select_related("teacher").all()
    total = courses.count()
    # also pass counts per course (enrollments)
    course_data = []
    for c in courses:
        enrolled = Enrollment.objects.filter(course=c).count()
        course_data.append({"course": c, "enrolled": enrolled})
    context = {"courses": course_data, "total_courses": total}
    return render(request, "school/course_list.html", context)

@login_required
def student_dashboard(request):
    # require user to have a Student profile
    try:
        student = request.user.student
    except Student.DoesNotExist:
        messages.error(request, "No student profile found for this account.")
        return redirect("school:home")
    enrolled_courses = student.courses.all()
    # courses available excluding ones already enrolled
    available = Course.objects.exclude(id__in=enrolled_courses.values_list("id", flat=True))
    context = {
        "student": student,
        "enrolled_courses": enrolled_courses,
        "available_courses": available,
        "total_courses_offered": Course.objects.count(),
    }
    return render(request, "school/student_dashboard.html", context)

@login_required
def teacher_dashboard(request):
    try:
        teacher = request.user.teacher
    except Teacher.DoesNotExist:
        messages.error(request, "No teacher profile found for this account.")
        return redirect("school:home")
    # courses taught
    courses = Course.objects.filter(teacher=teacher)
    course_info = []
    for c in courses:
        enrolled = Enrollment.objects.filter(course=c).count()
        course_info.append({"course": c, "enrolled": enrolled})
    context = {"teacher": teacher, "courses": course_info, "total_courses_offered": Course.objects.count()}
    return render(request, "school/teacher_dashboard.html", context)

@login_required
def enroll_course(request, course_id):
    try:
        student = request.user.student
    except Student.DoesNotExist:
        messages.error(request, "No student profile found.")
        return redirect("school:home")
    course = get_object_or_404(Course, id=course_id)
    # create enrollment if not exists
    enrollment, created = Enrollment.objects.get_or_create(student=student, course=course)
    if created:
        messages.success(request, f"Enrolled in {course.title}")
    else:
        messages.info(request, f"You are already enrolled in {course.title}")
    return redirect("school:student_dashboard")
