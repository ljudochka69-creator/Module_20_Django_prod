from django.urls import path

from myapiapp import views

urlpatterns = [
    path('hello/', views.hello_world_view, name="hello"),
    path('groups/', views.GroupsListView.as_view(), name="groups"),
]
