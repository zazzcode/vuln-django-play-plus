FROM python:3.13-slim AS base

COPY requirements.txt requirements-common.txt start-server.sh /opt/app/
RUN python -m pip install --no-cache-dir --only-binary=:all: -r /opt/app/requirements.txt

COPY vuln_django/ /opt/app/vuln_django/vuln_django
COPY static/ /opt/app/vuln_django/static
COPY templates/ /opt/app/vuln_django/templates
COPY polls/ /opt/app/vuln_django/polls
COPY accounts/ /opt/app/vuln_django/accounts
COPY api/ /opt/app/vuln_django/api
COPY discussion/ /opt/app/vuln_django/discussion
COPY library/ /opt/app/vuln_django/library
COPY integrations/ /opt/app/vuln_django/integrations
COPY results/ /opt/app/vuln_django/results
COPY reports/ /opt/app/vuln_django/reports
COPY workspaces/ /opt/app/vuln_django/workspaces
COPY manage.py /opt/app/vuln_django/

# Create a "micro" stage to run as a gunicorn container
FROM base AS micro
WORKDIR /opt/app/vuln_django
RUN apt-get update \
    && apt-get install -y --no-install-recommends tini util-linux \
    && rm -rf /var/lib/apt/lists/*
COPY scripts/run_local.py scripts/run_local.py
ENTRYPOINT ["/usr/bin/tini", "--"]
CMD ["/usr/bin/setpriv", "--reuid=www-data", "--regid=www-data", "--init-groups", "python", "scripts/run_local.py", "serve", "--port", "8010", "--gunicorn", "--create-superuser"]


# Create a "dev" stage as the default final build target.
#  - Includes sqlite and nginx
#  - Runs data migrations and loads demo data
FROM base AS dev

ARG DJANGO_SUPERUSER_USERNAME=admin
ARG DJANGO_SUPERUSER_PASSWORD=adminpassword
ARG DJANGO_SUPERUSER_EMAIL=admin@example.com

ENV DJANGO_SUPERUSER_USERNAME=${DJANGO_SUPERUSER_USERNAME}
ENV DJANGO_SUPERUSER_PASSWORD=${DJANGO_SUPERUSER_PASSWORD}
ENV DJANGO_SUPERUSER_EMAIL=${DJANGO_SUPERUSER_EMAIL}

EXPOSE 8020
WORKDIR /opt/app

RUN apt-get update && \
	apt-get install -y --no-install-recommends \
		nginx \
		vim \
		less

COPY ./nginx.default /etc/nginx/sites-available/default

RUN ln -sf /dev/stdout /var/log/nginx/access.log \
    && ln -sf /dev/stderr /var/log/nginx/error.log
RUN chown -R www-data:www-data /opt/app \
	&& python vuln_django/manage.py migrate
RUN python vuln_django/manage.py createsuperuser --no-input \
	&& python vuln_django/manage.py load_demo --force \
	&& chown -R www-data:www-data /opt/app

STOPSIGNAL SIGINT
CMD ["/opt/app/start-server.sh"]
