from django.urls import path
from .views import (
    RegisterView,
    ProjectListCreateAPIView,
    ProjectBugListCreateView,
    BugDetailView,
    IssueCommentsListCreateAPIView,
)

urlpatterns = [
    # 🔹 User register
    path("register/", RegisterView.as_view(), name="register"),

    # 🔹 Projects
    path("projects/", ProjectListCreateAPIView.as_view(), name="project-list"),
    path("projects/<int:project_id>/bugs/", ProjectBugListCreateView.as_view(), name="project-bugs"),

    # 🔹 Bugs
    path("bugs/<int:pk>/", BugDetailView.as_view(), name="bug-detail"),

    # 🔹 Comments (✅ this is what your frontend calls)
    path("bugs/<int:pk>/comments/", IssueCommentsListCreateAPIView.as_view(), name="bug-comments"),
]
