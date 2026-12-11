AUTHOR = 'Friends of Floating Heritage (FFHSIG)'
SITENAME = 'Friends of Floating Heritage'
SITEURL = ''

PATH = 'content'

ARTICLE_PATHS = ['articles']
PAGE_PATHS = ['pages', 'archive']

TIMEZONE = 'Europe/Dublin'

DEFAULT_LANG = 'en'

# Feed generation is usually not desired when developing
FEED_ALL_ATOM = None
CATEGORY_FEED_ATOM = None
TRANSLATION_FEED_ATOM = None
AUTHOR_FEED_ATOM = None
AUTHOR_FEED_RSS = None

# Navigation (zero 404 links; full Phase 1-4 + Explore + Search)
DISPLAY_PAGES_ON_MENU = False
MENUITEMS = (
    ('Home', '/'),
    ('Vessels', '/archive/vessels/index.html'),
    ('Archive', '/pages/archive.html'),
    ('Explore', '/archive/explore/index.html'),
    ('Search', '/pages/search.html'),
    ('About', '/pages/about.html'),
)

# Theme
THEME = 'theme'

# Blogroll
LINKS = ()

# Social widget
SOCIAL = ()

DEFAULT_PAGINATION = False

# Static paths
STATIC_PATHS = ['images', 'audio', 'js', 'data', 'documents']
