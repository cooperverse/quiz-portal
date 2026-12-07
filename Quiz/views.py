from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from .forms import RegisterForm, LoginForm, ParticipantForm, QuizForm, QuestionForm, OptionForm
from .models import Quiz, Question, Option, Participant, Result

def home(request):
    return render(request, 'Quiz/home.html')


def register(request):
    form = RegisterForm(request.POST or None)
    if form.is_valid():
        data = form.cleaned_data
        user = User.objects.create_user(
            username=data['username'],
            email=data['email'],
            password=data['password'],
        )
        login(request, user)
        return redirect('participant_info')
    return render(request, 'Quiz/register.html', {'form': form})


def user_login(request):
    form = LoginForm(request.POST or None)
    if form.is_valid():
        username = form.cleaned_data['username']
        password = form.cleaned_data['password']

        if '@' in username:
            found = User.objects.filter(email=username).first()
            if found:
                username = found.username

        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            if user.is_staff:
                return redirect('manage_quizzes')
            return redirect('dashboard')
        form.add_error(None, 'Wrong username/email or password.')
    return render(request, 'Quiz/login.html', {'form': form})


def user_logout(request):
    logout(request)
    return redirect('home')


@login_required
def participant_info(request):
    participant = Participant.objects.filter(user=request.user).first()
    form = ParticipantForm(request.POST or None, instance=participant)
    if form.is_valid():
        new_participant = form.save(commit=False)
        new_participant.user = request.user
        new_participant.save()
        messages.success(request, 'Your information is saved.')
        return redirect('dashboard')
    return render(request, 'Quiz/participant_info.html', {'form': form})


@login_required
def dashboard(request):
    if request.user.is_staff:
        return redirect('manage_quizzes')
    participant = Participant.objects.filter(user=request.user).first()
    if participant is None:
        messages.info(request, 'Please fill in your information first.')
        return redirect('participant_info')

    rows = []
    for quiz in Quiz.objects.all():
        result = Result.objects.filter(participant=participant, quiz=quiz).first()
        rows.append({'quiz': quiz, 'result': result})
    return render(request, 'Quiz/dashboard.html', {'rows': rows, 'participant': participant})


@login_required
def take_quiz(request, quiz_id):
    quiz = get_object_or_404(Quiz, id=quiz_id)
    participant = Participant.objects.filter(user=request.user).first()
    if participant is None:
        return redirect('participant_info')

    if Result.objects.filter(participant=participant, quiz=quiz).exists():
        messages.info(request, 'You already took this quiz.')
        return redirect('result', quiz_id=quiz.id)

    if request.method == 'POST':
        questions = quiz.question_set.all()
        score = 0
        for q in questions:
            chosen = request.POST.get('question_' + str(q.id))
            if chosen and chosen.isdigit():
                if q.option_set.filter(id=chosen, is_correct=True).exists():
                    score += 1
        Result.objects.create(participant=participant, quiz=quiz, score=score, total=questions.count())
        return redirect('result', quiz_id=quiz.id)

    questions = list(quiz.question_set.order_by('?'))
    for q in questions:
        q.random_options = list(q.option_set.order_by('?'))
    return render(request, 'Quiz/take_quiz.html', {'quiz': quiz, 'questions': questions})


@login_required
def result(request, quiz_id):
    quiz = get_object_or_404(Quiz, id=quiz_id)
    participant = Participant.objects.filter(user=request.user).first()
    my_result = Result.objects.filter(participant=participant, quiz=quiz).first()
    if my_result is None:
        return redirect('take_quiz', quiz_id=quiz.id)

    position = Result.objects.filter(quiz=quiz, score__gt=my_result.score).count() + 1
    all_results = Result.objects.filter(quiz=quiz).order_by('-score', 'submitted_at')
    return render(request, 'Quiz/result.html', {
        'quiz': quiz,
        'result': my_result,
        'position': position,
        'all_results': all_results,
        'total_participants': all_results.count(),
    })


@login_required
def manage_quizzes(request):
    if not request.user.is_staff:
        return redirect('dashboard')
    quizzes = Quiz.objects.all()
    return render(request, 'Quiz/manage_quizzes.html', {'quizzes': quizzes})


@login_required
def quiz_add(request):
    if not request.user.is_staff:
        return redirect('dashboard')
    form = QuizForm(request.POST or None)
    if form.is_valid():
        quiz = form.save()
        messages.success(request, 'Quiz created. Now add questions.')
        return redirect('quiz_detail', quiz_id=quiz.id)
    return render(request, 'Quiz/quiz_form.html', {'form': form, 'heading': 'Add Quiz'})


@login_required
def quiz_edit(request, quiz_id):
    if not request.user.is_staff:
        return redirect('dashboard')
    quiz = get_object_or_404(Quiz, id=quiz_id)
    form = QuizForm(request.POST or None, instance=quiz)
    if form.is_valid():
        form.save()
        messages.success(request, 'Quiz updated.')
        return redirect('quiz_detail', quiz_id=quiz.id)
    return render(request, 'Quiz/quiz_form.html', {'form': form, 'heading': 'Edit Quiz'})


@login_required
def quiz_delete(request, quiz_id):
    if not request.user.is_staff:
        return redirect('dashboard')
    quiz = get_object_or_404(Quiz, id=quiz_id)
    if request.method == 'POST':
        quiz.delete()
        messages.success(request, 'Quiz deleted.')
    return redirect('manage_quizzes')


@login_required
def quiz_detail(request, quiz_id):
    if not request.user.is_staff:
        return redirect('dashboard')
    quiz = get_object_or_404(Quiz, id=quiz_id)
    questions = list(quiz.question_set.all())
    for q in questions:
        q.has_correct = q.option_set.filter(is_correct=True).exists()
    return render(request, 'Quiz/quiz_detail.html', {'quiz': quiz, 'questions': questions})


@login_required
def quiz_results(request, quiz_id):
    if not request.user.is_staff:
        return redirect('dashboard')
    quiz = get_object_or_404(Quiz, id=quiz_id)
    results = Result.objects.filter(quiz=quiz).order_by('-score', 'submitted_at')
    return render(request, 'Quiz/quiz_results.html', {'quiz': quiz, 'results': results})


@login_required
def question_add(request, quiz_id):
    if not request.user.is_staff:
        return redirect('dashboard')
    quiz = get_object_or_404(Quiz, id=quiz_id)
    form = QuestionForm(request.POST or None)
    if form.is_valid():
        question = form.save(commit=False)
        question.quiz = quiz
        question.save()
        messages.success(request, 'Question added. Now add its options.')
        return redirect('quiz_detail', quiz_id=quiz.id)
    return render(request, 'Quiz/question_form.html', {'form': form, 'quiz': quiz, 'heading': 'Add Question'})


@login_required
def question_edit(request, question_id):
    if not request.user.is_staff:
        return redirect('dashboard')
    question = get_object_or_404(Question, id=question_id)
    form = QuestionForm(request.POST or None, instance=question)
    if form.is_valid():
        form.save()
        messages.success(request, 'Question updated.')
        return redirect('quiz_detail', quiz_id=question.quiz.id)
    return render(request, 'Quiz/question_form.html', {'form': form, 'quiz': question.quiz, 'heading': 'Edit Question'})


@login_required
def question_delete(request, question_id):
    if not request.user.is_staff:
        return redirect('dashboard')
    question = get_object_or_404(Question, id=question_id)
    quiz_id = question.quiz.id
    if request.method == 'POST':
        question.delete()
        messages.success(request, 'Question deleted.')
    return redirect('quiz_detail', quiz_id=quiz_id)


@login_required
def option_add(request, question_id):
    if not request.user.is_staff:
        return redirect('dashboard')
    question = get_object_or_404(Question, id=question_id)
    form = OptionForm(request.POST or None)
    if form.is_valid():
        option = form.save(commit=False)
        option.question = question
        option.save()
        messages.success(request, 'Option added.')
        return redirect('quiz_detail', quiz_id=question.quiz.id)
    return render(request, 'Quiz/option_form.html', {'form': form, 'question': question, 'heading': 'Add Option'})

@login_required
def option_edit(request, option_id):
    if not request.user.is_staff:
        return redirect('dashboard')
    option = get_object_or_404(Option, id=option_id)
    form = OptionForm(request.POST or None, instance=option)
    if form.is_valid():
        form.save()
        messages.success(request, 'Option updated.')
        return redirect('quiz_detail', quiz_id=option.question.quiz.id)
    return render(request, 'Quiz/option_form.html', {'form': form, 'question': option.question, 'heading': 'Edit Option'})

@login_required
def option_delete(request, option_id):
    if not request.user.is_staff:
        return redirect('dashboard')
    option = get_object_or_404(Option, id=option_id)
    quiz_id = option.question.quiz.id
    if request.method == 'POST':
        option.delete()
        messages.success(request, 'Option deleted.')
    return redirect('quiz_detail', quiz_id=quiz_id)
