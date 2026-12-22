import re

DEFAULT_HOST = "admin.plandalf.dev"
HOST = re.compile(r"\A(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+plandalf\.dev\Z")
