FROM python:3.14

# https://docs.python.org/3/library/sys.html#sys.stdout
# When interactive, the stdout stream is line-buffered.
# Otherwise, it is block-buffered like regular text files.
# The stderr stream is line-buffered in both cases.
# You can make both streams unbuffered
# by passing the -u command-line option
# or setting the PYTHONUNBUFFERED environment variable.
ENV PYTHONUNBUFFERED=1

WORKDIR /app

COPY requirements.txt requirements.txt

RUN pip install --upgrade pip
RUN pip install -r requirements.txt

COPY mysite .

CMD ["gunicorn", "mysite.wsgi:application", "--bind", "0.0.0:8000"]
