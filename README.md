# Plandalf for django CMS

Add a Buy button, a Checkout on the page or a Deadline timer. Sellers need a [Plandalf account](https://plandalf.com). Checkouts are [Free for your first $2k in sales](https://plandalf.com/pricing). The Django app uses the [MIT licence](LICENSE).

## Install v1.0.0

In an existing django CMS project, pin a [compatible pair](https://docs.django-cms.org/en/release-5.0.x/#software-version-requirements-and-release-notes). Tests ran on Python 3.13.12 with django CMS 5.0.13 and Django 5.2.20 or 6.0.11, and django CMS 5.1.3 with Django 5.2.20, 6.0.11 or 6.1.4. The tests included djangocms-text 1.1.1 and djangocms-versioning 2.8.0.

Install the GitHub release wheel. This package is not yet on PyPI.

```sh
python -m pip install https://github.com/plandalf/djangocms-plandalf/releases/download/v1.0.0/djangocms_plandalf-1.0.0-py3-none-any.whl
```

Add `"djangocms_plandalf"` to INSTALLED_APPS. Keep Django Sites, admin, CSRF middleware, the request and sekizai context processors, and app template discovery enabled. Run `python manage.py migrate`, collect static files with your usual deployment and restart. All three plugins register together.

Keep the existing toolbar and placeholders. Check the base template has these tags once. Put the sitewide include before the final JS block in every base template where the setting should apply.

```django
{% load cms_tags sekizai_tags %}
<head>{% render_block "css" %}</head>
<body>
  {% cms_toolbar %}
  <main>{% placeholder "content" %}</main>
  {% include "djangocms_plandalf/sitewide.html" %}
  {% render_block "js" %}
</body>
```

## Configure

In Django admin open **Plandalf → Plandalf settings** and choose Add. Select the Site and save one record per Site. Defaults are admin.plandalf.dev, Live and Load on every page off. For Deadline timers enter your shop’s own lowercase Plandalf host, without a scheme, port or path.

**Before selecting Test, add your site's address in Plandalf under Settings → Advanced → Test domains and connect a Stripe test account. Without both the checkout is live even when you choose Test.** Check the [test instructions](https://plandalf.com/docs/get-started/test-mode) before entering payment details.

## Add a plugin

In the frontend editor or structure board, choose **Add plugin → Plandalf** in a visible placeholder. In djangocms-text you can also insert these inside text: save the text once, open it again and use the puzzle icon in its toolbar. If your project restricts plugins, allow PlandalfButton, PlandalfCheckout and PlandalfTimer.

- **Buy button** takes a Checkout slug or link and button text. Choose how it opens, size and alignment. Enter your theme’s button classes or keep `button`. Optionally enter a Deadline timer slug to apply.
- **Checkout on the page** takes the same slug or link. Both Checkout plugins use the last path segment of a link and inherit the Site mode unless you override it.
- **Deadline timer** takes a timer slug. Choose In the page, Floating bar or Strip at the top of the page.

Save and preview. Edit mode shows labels. Preview shows real elements. Before going live, review the Site and plugin modes, remove the production address from Test domains and select Live. Publish, clear caches and check the Checkout, price and timer signed out.

## Browser requests and caching

The visitor’s browser requests one async script from `https://<host>/js/plandalf-sdk.js` on pages containing a valid element or on every page using the include if enabled. The script requests Checkout and timer content from Plandalf. Django sends no requests to Plandalf and stores no seller credentials.

Sekizai combines duplicate script entries. Keep shared caches separate per Site. **Purge placeholder, page and proxy caches after changing settings**, including mode and host. Cached HTML retains the old settings until purged or expired.

The Checkout renders in the document. For a content security policy, review the [required hosts and inline styles](https://plandalf.com/docs/help/troubleshooting#csp). Run `python manage.py shell -c "from djangocms_plandalf.csp import sources; print(sources('shop.plandalf.dev'))"` with your host for directive additions covering Plandalf, Stripe, PayPal, fonts and images. Merge them into your existing policy and allow inline style attributes where required. This app leaves headers unchanged.

## Remove

Back up the database. Remove the three plugins from pages and text, publish changes and check saved drafts before deletion. Remove the sitewide include and any CSP helper imports. Run `python manage.py migrate djangocms_plandalf zero` to delete settings and plugin data, remove the app from INSTALLED_APPS, then run `python -m pip uninstall djangocms-plandalf`. Restart and purge caches. Older versions can no longer recover deleted plugin data. Remaining CMS plugin references can produce missing-plugin log entries.

## Development

Install the pinned CMS and Django pair, djangocms-versioning, djangocms-text and Ruff in a virtual environment. Run `./test.sh` for migrations, rendering, admin, cache and formatting checks.
