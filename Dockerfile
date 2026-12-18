FROM python:3.14

# https://docs.python.org/3/library/sys.html#sys.stdout
# When interactive, the stdout stream is line-buffered.
# Otherwise, it is block-buffered like regular text files.
# The stderr stream is line-buffered in both cases.
# You can make both streams unbuffered
# by passing the -u command-line option
# or setting the PYTHONUNBUFFERED environment variable.
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1

WORKDIR /app

RUN pip install --upgrade pip "poetry==2.5.3"
RUN poetry config virtualenvs.create false --local
COPY pyproject.toml poetry.lock ./
RUN poetry install

COPY mysite .

EXPOSE 8000

CMD ["gunicorn", "mysite.wsgi:application", "--bind", "0.0.0.0:8000"]
