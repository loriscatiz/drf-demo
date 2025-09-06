from rest_framework import viewsets, filters, pagination
from .models import Author, Book
from .serializers import AuthorSerializer, BookSerializer


class LargeResultsSetPagination(pagination.PageNumberPagination):
    page_size = 2
    page_size_query_param = "page_size"
    max_page_size = 10000


class AuthorViewSet(viewsets.ModelViewSet):
    queryset = Author.objects.all()
    serializer_class = AuthorSerializer
    filter_backends = [filters.SearchFilter]
    search_fields = ["name"]
    pagination_class = LargeResultsSetPagination


class BookViewSet(viewsets.ModelViewSet):
    queryset = Book.objects.all()
    serializer_class = BookSerializer

    def get_queryset(self):  # type: ignore
        author = self.request.GET.get("author")
        title = self.request.GET.get("title") or ""

        books = Book.objects.filter(title__icontains=title)
        if author:
            books = books.filter(author=author)
        return books

    def perform_create(self, serializer):
        # Example customization: auto-assign published year if missing
        if not serializer.validated_data.get("published"):
            from datetime import date

            serializer.save(published=date.today())
        else:
            serializer.save()
