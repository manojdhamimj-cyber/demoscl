class MediaCacheMiddleware:
    """
    Middleware to enforce browser caching for static assets and uploaded media images.
    Sets Cache-Control: public, max-age=2592000 (30 days), immutable on image & asset responses.
    """
    CACHE_EXTENSIONS = (
        '.jpg', '.jpeg', '.png', '.gif', '.svg', '.webp', '.ico', '.avif',
        '.woff', '.woff2', '.ttf', '.eot', '.css', '.js'
    )

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        path = request.path_info.lower()

        # Target media uploads, static assets, and image files
        if path.startswith('/media/') or path.startswith('/static/') or any(path.endswith(ext) for ext in self.CACHE_EXTENSIONS):
            if response.status_code in (200, 304) and 'Cache-Control' not in response:
                response['Cache-Control'] = 'public, max-age=2592000, immutable'

        return response
