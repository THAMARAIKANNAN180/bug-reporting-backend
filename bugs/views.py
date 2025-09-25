from django.shortcuts import get_object_or_404
from django.contrib.auth.models import User
from rest_framework import generics, permissions, status
from rest_framework.response import Response
from .models import Project, Issue, Comment
from .serializers import (
    UserSerializer,
    ProjectSerializer,
    IssueSerializer,
    IssueCreateSerializer,
    IssueUpdateSerializer,
    CommentSerializer,
)
from .permissions import IsReporterOrAssignee


# 🔹 User Registration
class RegisterView(generics.CreateAPIView):
    queryset = User.objects.all()
    permission_classes = [permissions.AllowAny]

    def post(self, request, *args, **kwargs):
        username = request.data.get("username")
        password = request.data.get("password")
        email = request.data.get("email", "")

        if not username or not password:
            return Response({"detail": "username and password required"},
                            status=status.HTTP_400_BAD_REQUEST)

        user = User.objects.create_user(username=username, email=email, password=password)
        return Response(UserSerializer(user).data, status=status.HTTP_201_CREATED)


# 🔹 List + Create Projects
class ProjectListCreateAPIView(generics.ListCreateAPIView):
    queryset = Project.objects.all().order_by("-created_at")
    serializer_class = ProjectSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]


# 🔹 List + Create Bugs under a Project
class ProjectBugListCreateView(generics.ListCreateAPIView):
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        project_id = self.kwargs["project_id"]
        return Issue.objects.filter(project_id=project_id) \
            .select_related("project", "reporter", "assignee") \
            .prefetch_related("comments") \
            .order_by("-created_at")

    def get_serializer_class(self):
        if self.request.method == "POST":
            return IssueCreateSerializer
        return IssueSerializer

    def perform_create(self, serializer):
        project_id = self.kwargs["project_id"]
        project = get_object_or_404(Project, id=project_id)
        serializer.save(
            project=project,
            reporter=self.request.user
        )


# 🔹 Retrieve / Update / Delete Bug
class BugDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Issue.objects.all().select_related("project", "reporter", "assignee").prefetch_related("comments")
    permission_classes = [permissions.IsAuthenticated, IsReporterOrAssignee]

    def get_serializer_class(self):
        if self.request.method in ["PUT", "PATCH"]:
            return IssueUpdateSerializer
        return IssueSerializer


# 🔹 List + Create Comments on a Bug
class IssueCommentsListCreateAPIView(generics.ListCreateAPIView):
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]
    serializer_class = CommentSerializer

    def get_issue(self):
        return get_object_or_404(Issue, pk=self.kwargs["pk"])

    def get_queryset(self):
        issue = self.get_issue()
        return Comment.objects.filter(issue=issue).select_related("author").order_by("created_at")

    def perform_create(self, serializer):
        issue = self.get_issue()
        serializer.save(author=self.request.user, issue=issue)
