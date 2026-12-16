from django.urls import path

from . import views

urlpatterns = [
    path("", views.ask, name="ask"),
    path("answer/<uuid:pk>/", views.answer, name="answer"),
    path("mine/", views.history, name="history"),
    path("accounts/signup/", views.signup, name="signup"),
]
