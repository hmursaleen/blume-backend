from rest_framework.pagination import PageNumberPagination

class CustomPageNumberPagination(PageNumberPagination):
    """
    Custom pagination class for consistent page size and query parameter.
    """
    page_size = 20
    page_size_query_param = 'page_size' # Allows client to specify page size (e.g., ?page_size=50)
    max_page_size = 100
