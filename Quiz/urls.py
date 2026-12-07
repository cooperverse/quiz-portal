from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('register/', views.register, name='register'),
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),
    path('participant/', views.participant_info, name='participant_info'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('quiz/<int:quiz_id>/', views.take_quiz, name='take_quiz'),
    path('quiz/<int:quiz_id>/result/', views.result, name='result'),

    # admin pages
    path('manage/', views.manage_quizzes, name='manage_quizzes'),
    path('manage/quiz/add/', views.quiz_add, name='quiz_add'),
    path('manage/quiz/<int:quiz_id>/', views.quiz_detail, name='quiz_detail'),
    path('manage/quiz/<int:quiz_id>/edit/', views.quiz_edit, name='quiz_edit'),
    path('manage/quiz/<int:quiz_id>/delete/', views.quiz_delete, name='quiz_delete'),
    path('manage/quiz/<int:quiz_id>/results/', views.quiz_results, name='quiz_results'),
    path('manage/quiz/<int:quiz_id>/question/add/', views.question_add, name='question_add'),
    path('manage/question/<int:question_id>/edit/', views.question_edit, name='question_edit'),
    path('manage/question/<int:question_id>/delete/', views.question_delete, name='question_delete'),
    path('manage/question/<int:question_id>/option/add/', views.option_add, name='option_add'),
    path('manage/option/<int:option_id>/edit/', views.option_edit, name='option_edit'),
    path('manage/option/<int:option_id>/delete/', views.option_delete, name='option_delete'),
]
