# search/urls.py
from django.urls import path
from .views import (
    SearchHistoryListView,
    AddSearchTermView,
    DeleteSearchTermView,
    ClearSearchHistoryView
    ,ProductSearchView,ProductFilterView
)

urlpatterns = [
    path('history/', SearchHistoryListView.as_view(), name='search-history'),
    path('history/add/', AddSearchTermView.as_view(), name='add-search-term'),
    path('history/delete/<int:term_id>/', DeleteSearchTermView.as_view(), name='delete-search-term'),
    path('history/clear/', ClearSearchHistoryView.as_view(), name='clear-search-history'),
     path('search/', ProductSearchView.as_view(), name='product-search'),
     path('filter/', ProductFilterView.as_view(), name='product-filter'),
]
