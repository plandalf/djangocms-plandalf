"""Optional additions for a site's existing django-csp directives."""


def sources(host="admin.plandalf.dev"):
    from .hosts import HOST

    if len(host) > 253 or not HOST.fullmatch(host):
        raise ValueError("Invalid Plandalf host")
    origin = "https://" + host
    stripe = ["https://js.stripe.com", "https://*.js.stripe.com"]
    paypal = "https://*.paypal.com"
    assets = "https://*.paypalobjects.com"
    fonts = "https://fonts.googleapis.com"
    static = "https://fonts.gstatic.com"
    return {
        "script-src-elem": [origin, *stripe, paypal, assets],
        "frame-src": [origin, *stripe, "https://hooks.stripe.com", paypal],
        "connect-src": [
            origin,
            "https://countdown.plandalf.dev",
            "https://api.stripe.com",
            paypal,
            fonts,
            static,
        ],
        "style-src-elem": ["'unsafe-inline'", fonts],
        "font-src": ["data:", static],
        "img-src": [
            "data:",
            origin,
            "https://plandalf.dev",
            "https://*.r2.cloudflarestorage.com",
            assets,
        ],
    }
