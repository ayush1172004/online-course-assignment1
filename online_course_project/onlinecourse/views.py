from django.shortcuts import get_object_or_404, render

from .models import Choice, Course, Enrollment, Submission


def home(request):
    course = Course.objects.first()
    return render(request, "onlinecourse/home.html", {"course": course})


def course_details(request, course_id):
    course = get_object_or_404(Course, pk=course_id)
    return render(
        request,
        "onlinecourse/course_details_bootstrap.html",
        {"course": course, "lessons": course.lessons.all()},
    )


def submit(request, course_id):
    course = get_object_or_404(Course, pk=course_id)
    enrollment = Enrollment.objects.first()
    total_questions = 0
    correct_answers = 0

    if request.method == "POST":
        for lesson in course.lessons.all():
            for question in lesson.questions.all():
                total_questions += 1
                choice_id = request.POST.get(f"question-{question.id}")
                if not choice_id:
                    continue

                selected_choice = get_object_or_404(Choice, pk=choice_id)
                is_correct = selected_choice.is_correct
                if is_correct:
                    correct_answers += 1

                if enrollment:
                    Submission.objects.create(
                        enrollment=enrollment,
                        question=question,
                        selected_choice=selected_choice,
                        is_correct=is_correct,
                    )

    score = int((correct_answers / total_questions) * 100) if total_questions else 0
    return render(
        request,
        "onlinecourse/exam_result.html",
        {
            "course": course,
            "score": score,
            "correct_answers": correct_answers,
            "total_questions": total_questions,
        },
    )


def show_exam_result(request, course_id):
    course = get_object_or_404(Course, pk=course_id)
    submissions = Submission.objects.filter(question__lesson__course=course).select_related(
        "question", "selected_choice"
    )
    total_questions = submissions.count()
    correct_answers = submissions.filter(is_correct=True).count()
    score = int((correct_answers / total_questions) * 100) if total_questions else 0

    return render(
        request,
        "onlinecourse/exam_result.html",
        {
            "course": course,
            "submissions": submissions,
            "score": score,
            "correct_answers": correct_answers,
            "total_questions": total_questions,
        },
    )
