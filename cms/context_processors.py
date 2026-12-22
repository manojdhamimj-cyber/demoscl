from .models import SiteConfig

def site_config(request):
    """
    Injects site configuration and current URL into every template context.
    This ensures branding (logo, name) and SEO metadata work site-wide,
    even on static pages and error handlers.
    """
    config = SiteConfig.objects.first() or SiteConfig()
    return {
        'site_config': config,
        'config': config,
        'current_url': request.build_absolute_uri() if hasattr(request, 'build_absolute_uri') else None,
    }
