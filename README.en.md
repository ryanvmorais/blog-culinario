![Blog Culinário: home page on desktop, with the search and the newest recipe, and a recipe page on a phone](assets/blog-culinario-django-home-desktop-e-celular.webp)

# <img align="absmiddle" alt="Blog Culinário logo: a steaming bowl" src="static/img/favicon.svg" width="30"> Blog Culinário

[Português (Brasil)](README.md) · **English**

![Python](https://img.shields.io/badge/Python-3.12+-3776AB?logo=python&logoColor=white)
![Django](https://img.shields.io/badge/Django-6.1-092E20?logo=django&logoColor=white)
[![CI](https://img.shields.io/github/actions/workflow/status/ryanvmorais/blog-culinario/ci.yml?label=CI&logo=githubactions&logoColor=white)](https://github.com/ryanvmorais/blog-culinario/actions/workflows/ci.yml)
![license](https://img.shields.io/badge/license-MIT-green?logo=opensourceinitiative&logoColor=white)

🔗 **[See the live demo](https://blog-culinario.ryanmorais.com.br/)** (the site itself is in Portuguese)

This repository contains a **multi-page recipe blog in Django** (Blog Culinário), built as educational material. It is not (just) a recipe site: it is a reference for anyone learning to build a complete web application in Python, with **domain modeling**, **built-in authentication** and **applied security**, going beyond the basic tutorial CRUD. The site itself and the code names (`Receita`, `Categoria`, `Comentario`) are in Brazilian Portuguese, the language of the course this project belongs to.

### 🎯 Project Goal:

Show how the pieces of a real Django application fit together (modeling, views, templates with inheritance, forms, a customized admin, image upload and security) in code you can read from top to bottom and understand the reason behind each decision, not just the "how".

---

### 📚 What will you learn from this project?

This project was structured to consolidate core software engineering pillars:

- **Domain Modeling:** real relationships between `Receita` (recipe), `Categoria` (category), `Tag` and `Comentario` (comment), with an explicit `on_delete` policy for each one.
- **Two View Styles:** function-based (`nucleo`) and class-based (`receitas`), side by side, so you can compare the two approaches.
- **Custom Design System:** template inheritance (`base.html` + blocks) and plain CSS in `static/css/tokens.css`, with no frontend framework and no build step. Fonts are hosted in the project, the light and dark themes follow the system using color variables only, and a visual catalog lives in `docs/design-system.html`.
- **Built-in Authentication:** `django.contrib.auth` with no external library, with a per-IP limit on login attempts, on both the site login and the Admin login.
- **Applied Security:** honeypot and time-trap on the comment form, image upload validation, Django's native Content-Security-Policy and `Permissions-Policy`, secrets kept out of the code.
- **Performance and Production:** `select_related` and `prefetch_related` against the N+1 problem in the lists, and one-year HSTS with preload, HTTPS redirect and secure cookies in production.
- **Audited Interface:** accessibility checked in a real browser (axe-core, keyboard, contrast, dark theme) and guarded by tests, starting from spec 008.
- **Automated Quality:** a suite of more than 500 `pytest` tests and a CI pipeline that runs the same quality gate used locally.

---

### 🧠 Implementation Guide (The Logic Behind the Code):

For beginners, the biggest challenge is not memorizing Django commands but understanding how to **assemble the reasoning** of a real application. Here are the pillars behind this project:

1. **Apps by Domain, not by Layer:** `nucleo` (institutional pages), `receitas` (the main domain) and `usuarios` (authentication). Each app fits in a sentence, which makes it easy to know where to make a change.
2. **Per-Environment Configuration:** `settings/` is a package, not a single file. `base.py` holds what never changes; `dev.py` and `prod.py` only override what is specific to the environment. It is the pattern that avoids the classic "I forgot to change DEBUG before deploying".
3. **A Database Chosen on Purpose:** SQLite not out of laziness, but by decision: zero configuration for whoever clones the repo, since the goal is to learn Django, not to administer a database.
4. **Visual Identity from Scratch:** a small design system in `static/css/tokens.css` (colors, typography and spacing as CSS variables) keeps the project 100% focused on Python, without hiding how a front end is put together.
5. **Layered Security:** per-IP attempt limits, with IPv6 grouped by /64 network (login, Admin, sign-up and comments) and a honeypot + time-trap on the comment form, implemented from the findings of a real security audit, not from speculation.
6. **Spec-Driven Development:** every new feature is born in `specs/` before the code, with requirements, design and tasks, and approval before moving to the next phase.
7. **Search and Filters in the URL Itself:** the search (in titles and ingredients, with `Q` and `icontains`) and the category pills are just a GET form and links. The `ListView` reads the filters in `get_queryset`, each pill keeps the search term, and the result is an address you can share, without a single line of JavaScript.

<picture>
  <source media="(prefers-reduced-motion: reduce)" srcset="assets/blog-culinario-django-busca-por-ingrediente-parada-en.webp">
  <img alt="Five-step animation of the live demo: the recipe list with an empty search field; the word tomate typed in; 5 recipes for &quot;tomate&quot;; the Massas (pasta) pill active, with 2 recipes in Massas for &quot;tomate&quot;; and the Lasanha à bolonhesa recipe open, with ingredients and steps" src="assets/blog-culinario-django-busca-por-ingrediente-en.webp">
</picture>

_The live demo, in five steps: searching for "tomate" (tomato) finds 5 recipes, the Massas (pasta) pill filters without losing the search, and the recipe opens with ingredients and steps._

---

### 🛠️ Technologies and Tools:

To give you the best learning experience, the project uses the following technologies:

| Tool | Description |
| :--- | :--- |
| **Python 3.12+** | The project's base language. |
| **Django 6.1** | "Batteries included" web framework, for all the logic, the ORM and the admin. |
| **SQLite** | Relational database: one file, zero configuration. |
| **uv** | Dependency and virtual environment manager, with a reproducible lockfile. |
| **Pillow** | Processes and validates the recipes' cover images. |
| **django-environ** | Reads `SECRET_KEY`, `ALLOWED_HOSTS` and the other settings from the environment instead of leaving them in the code. |
| **WhiteNoise** | Serves static files in production without needing Nginx or a CDN. |
| **Gunicorn** | Production WSGI server, installed only by the build recipe (`railpack.json`). |

The quality tools (Ruff, Mypy and Pytest) are in [Quality and tests](#quality-and-tests). For the reasoning behind each choice (and the alternatives that were discarded), see [docs/stack.md](docs/stack.md).

---

### ⚙️ How to run the project locally:

**Prerequisites:** [Python 3.12+](https://www.python.org/downloads/) and [uv](https://docs.astral.sh/uv/getting-started/installation/), which creates and manages the virtual environment automatically. To check, run `python --version` and `uv --version`.

1.  **Clone the repository:**
    ```bash
    git clone https://github.com/ryanvmorais/blog-culinario.git
    cd blog-culinario
    ```
2.  **Install the dependencies:**
    ```bash
    uv sync
    ```
3.  **Create the `.env` and generate the secret key:** copy the template and paste the generated key into the `SECRET_KEY=` line of `.env`. It is the only required variable; without it, the site does not start.
    ```bash
    cp .env.example .env
    uv run python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
    ```
4.  **Create the database tables:**
    ```bash
    uv run python manage.py migrate
    ```
5.  **Start the server:**
    ```bash
    uv run python manage.py runserver
    ```

Open `http://127.0.0.1:8000/`. Apart from `SECRET_KEY`, no variable needs to be set to run locally; see `.env.example` if you want to customize something.

Want to see the site with sample recipes without signing anyone up? Run `uv run python manage.py semear_dados_demo`: it creates fictional recipes, covers and comments (development only, and without duplicating them if you run it again).

Want to see how the public demo behaves? Start the server with `MODO_DEMONSTRACAO=True` (in `.env`) and run `uv run python manage.py criar_conta_demonstracao`: sign-up and comments are validated but nothing is saved, the login page shows the demo account, and `/.well-known/security.txt` starts answering with the repository's security contact.

Going to publish your own? Set `URL_PUBLICA` (scheme and host only, like `https://blog.example.com`) in `.env`: pages get a `<link rel="canonical">`, an `og:url` and the shared link image (`og:image`) with that address, and `/sitemap.xml` lists the home page, the recipe list and every published recipe. `/robots.txt` always answers and, with the variable set, points to the sitemap.

Hosting on Railway? The build recipe lives in `railpack.json`: it installs the dependencies from `uv.lock`, with gunicorn (the `prod` extra), runs `collectstatic` at build time and, at start, `migrate` before gunicorn, always with `blog_culinario.settings.prod`. Mount a volume and point `DIRETORIO_DADOS` at it (e.g. `/data`): the database, the cover images and the rate-limit cache live there and survive every deploy. With Cloudflare in front, create a transform rule that adds the `X-Origin-Verify` header with a secret and put the same value in `ORIGEM_SEGREDO`: the site then refuses any request that did not come through Cloudflare, and rate limiting uses the visitor's real IP (`CF-Connecting-IP`). Without that lock, behind a proxy, every visitor shares the same login and comment limit. The full list of variables is in `.env.example`.

> ⚠️ **Note about the Admin:** want a user to access `/admin/`? Run `uv run python manage.py createsuperuser` and follow the instructions in the terminal. When publishing, you can move the panel off the default path by setting `ADMIN_URL` (e.g. `painel-secreto/`) in `.env`; `/robots.txt` does not mention the path.

---

### Quality and tests

The project runs an automated test suite (`pytest`) and a quality gate before any commit:

```bash
# Lint + import order
uv run ruff check .

# Formatting
uv run ruff format --check .

# Type checking
uv run mypy .

# Tests
uv run pytest
```

The gate is versioned in `.githooks/pre-commit`: turn it on once per clone with `git config core.hooksPath .githooks`, and the commit stops when any step fails.

The same gate runs automatically in CI (`.github/workflows/ci.yml`) on every PR and every push to `main`, from Python 3.12 (the project's floor) to 3.15. Every Monday, `.github/workflows/pip-audit.yml` audits `uv.lock` for CVEs and only fails on high, critical or unknown severity (`scripts/auditoria_severidade.py`). `.github/workflows/codeql.yml` runs CodeQL (Python, JavaScript and the workflows themselves) on every PR, every push to `main` and on Sundays; alerts go to the Security tab. The `.github/workflows/lighthouse.yml` audits the public pages (accessibility, SEO, contrast, touch targets, CLS and weight) on mobile and desktop on every PR that changes the interface and on every push to `main`; it does not block the merge, because Lighthouse varies on a shared server. For the map of each technology in the stack (what it is, why it was chosen, what to study), see [docs/stack.md](docs/stack.md). For the specification of each feature, see [specs/](specs/). For the details of architecture and conventions, see [CLAUDE.md](CLAUDE.md).

---

### 📋 Practice activities (Extension Challenges):

To practice what you learned and master Django, try implementing these new features:

1. **🔍 Filter by Preparation Time:** add a filterable `tempo_de_preparo` (preparation time) field to the recipe list.
   - **What You Learn:** `QuerySet.filter()` combined with a search form.
2. **🎲 Random Recipe:** create a route that leads to a published recipe chosen at random.
   - **What You Learn:** Django's `order_by("?")` and the performance limits of that approach on a larger database.
3. **💬 Comment Pagination:** paginate the comments of a recipe that has many of them.
   - **What You Learn:** `Paginator` applied to a related queryset (not to the whole page), and how to adjust the template to paginate only one section.
4. **🐘 Switch the Database:** replace SQLite with PostgreSQL in a separate environment.
   - **What You Learn:** how `DATABASES` isolates the project from the physical database: the rest of the code does not change a single line.

---

### 🧭 Keep practicing:

This project is part of a Python study path. After this one, try:

- **[webvigil](https://github.com/ryanvmorais/webvigil):** a web vulnerability scanner (DAST) in Python, to see security from the other side.
- **[Dynamic Portfolio with Django](https://github.com/ryanvmorais/portfolio-dinamico):** another Django project, focused on advanced security (honeypot, rate limit, CSP) and query optimization.

See all the projects and videos on the channel at [aprenda-com-ryan-morais](https://github.com/ryanvmorais/aprenda-com-ryan-morais).

---

### 💡 Got a question or a suggestion?

Did you find something that could be clearer for learners, have trouble with a setup step, or think of an improvement that would make this project even more useful as a reference? I'm here to help!

- **Open an [Issue](https://github.com/ryanvmorais/blog-culinario/issues):** describe your question or suggestion. It is the best way to build a solid reference for the community and to help other developers who may have the same question.
- **Contribute code:** want to propose an improvement? See the step-by-step in [CONTRIBUTING.md](CONTRIBUTING.md).
- **Send me an email:** if you prefer something more private, write to [**contato@ryanmorais.com.br**](mailto:contato@ryanmorais.com.br).

I will be very happy to follow your progress with the Django framework and to receive your feedback to keep improving the quality of this study material! 🤝

---

### ⚖️ License

This project is under the **MIT License**. That means you can use, copy and modify the code freely, including in your own projects. For more details, see the [LICENSE](LICENSE) file.
